"""Store a Barracks production list larger than the 200 database fields."""

import struct

from hero_tables import pefile
from keystone import Ks, KS_ARCH_X86, KS_MODE_32


def add_barracks_roster(executable, key, tech_ids):
    raw = bytearray(executable)
    pe = pefile.PE(data=executable)
    section = pe.sections[-1]
    start = section.PointerToRawData
    assert section.Name.rstrip(b'\0') == b'.eevox' and start + section.SizeOfRawData == len(raw)
    base = pe.OPTIONAL_HEADER.ImageBase
    va = base + section.VirtualAddress
    count = len(tech_ids)
    assert count > 200 and len(set(tech_ids)) == count
    content = bytearray(raw[start:start + section.Misc_VirtualSize])
    content.extend(b'\0' * (-len(content) % 16))
    roster = va + len(content)
    content.extend(struct.pack(f'<{count}I', *tech_ids))
    assembler = Ks(KS_ARCH_X86, KS_MODE_32)

    def hook(address, expected, body):
        old = bytes.fromhex(expected)
        assert len(old) >= 5
        offset = pe.get_offset_from_rva(address - base)
        assert raw[offset:offset + len(old)] == old, (key, hex(address), raw[offset:offset + len(old)].hex())
        trampoline = va + len(content)
        code, _ = assembler.asm(body, addr=trampoline)
        content.extend(code)
        raw[offset:offset + len(old)] = b'\xe9' + struct.pack('<i', trampoline - address - 5) + b'\x90' * (len(old) - 5)

    if key == 'aoc':
        hook(0x62f363, 'ff b3 74 03 00 00', f'''
            cmp dword ptr [ebx+0x74], 34
            jne original
            cmp dword ptr [ebx+0x374], 200
            jne original
            push {count}
            mov ecx, edi
            call 0x41d79b
            mov edx, [esi+0x30]
            xor eax, eax
          copy_id:
            mov ecx, [{roster}+eax*4]
            mov [edx+eax*4], ecx
            inc eax
            cmp eax, {count}
            jb copy_id
            jmp 0x62f394
          original:
            push dword ptr [ebx+0x374]
            jmp 0x62f369
        ''')
    else:
        hook(0x61c6f7, '8b 83 74 03 00 00', f'''
            mov eax, [ebx+0x374]
            pushfd
            cmp dword ptr [ebx+0x74], 34
            jne ordinary
            cmp eax, 200
            jne ordinary
            mov eax, {count}
          ordinary:
            popfd
            jmp 0x61c6fd
        ''')
        readers = (
            (0x40bf1e, '8d 7c 87 2c 40', 'edi', f'lea edi,[eax*4+{roster}]', 'lea edi,[edi+eax*4+0x2c]', 'inc eax'),
            (0x61ce84, '8d 46 2c 8b f8', 'esi', f'mov eax,{roster}', 'lea eax,[esi+0x2c]', 'mov edi,eax'),
            (0x65206e, '83 c7 2c 89 7c 24 18', 'edi', f'mov edi,{roster}', 'lea edi,[edi+0x2c]', 'mov [esp+0x18],edi'),
        )
        for address, expected, source, extended, original, after in readers:
            resume = address + len(bytes.fromhex(expected))
            hook(address, expected, f'''
                pushfd
                cmp dword ptr [{source}+0x4b8], 34
                jne ordinary
                cmp dword ptr [{source}+0x544], 200
                jbe ordinary
                {extended}
                jmp done
              ordinary:
                {original}
              done:
                popfd
                {after}
                jmp {resume}
            ''')

        # These loops branch back to the instruction right after the list address is loaded, so the
        # jump has to replace the count check in front of it and return to the untouched loop head.
        loops = (
            (0x45acb8, '4f 78 3c 8d 5c b8 2c', 'dec edi', 'js 0x45acf7', 'eax',
             f'lea ebx,[edi*4+{roster}]', 'lea ebx,[eax+edi*4+0x2c]', 0x45acbf),
            (0x48eef4, '89 5d f4 0f 8e 8b 01 00 00', 'mov [ebp-0xc],ebx', 'jle 0x48f088', 'edi',
             f'mov ebx,{roster}', 'lea ebx,[edi+0x2c]', 0x48ef00),
            (0x621563, '83 be 44 05 00 00 00', 'cmp dword ptr [esi+0x544],0', 'jle 0x6215c9', 'esi',
             f'mov edi,{roster}', 'lea edi,[esi+0x2c]', 0x62156f),
            (0x623d5d, '83 be 44 05 00 00 00', 'cmp dword ptr [esi+0x544],0', 'jle 0x623dc3', 'esi',
             f'mov edi,{roster}', 'lea edi,[esi+0x2c]', 0x623d69),
        )
        for address, expected, first, leave, source, extended, original, head in loops:
            hook(address, expected, f'''
                {first}
                {leave}
                cmp dword ptr [{source}+0x4b8], 34
                jne ordinary
                cmp dword ptr [{source}+0x544], 200
                jbe ordinary
                {extended}
                jmp {head}
              ordinary:
                {original}
                jmp {head}
            ''')

    def align(size, boundary):
        return (size + boundary - 1) // boundary * boundary

    header = section.get_file_offset()
    size = align(len(content), pe.OPTIONAL_HEADER.FileAlignment)
    struct.pack_into('<I', raw, header + 8, len(content))
    struct.pack_into('<I', raw, header + 16, size)
    struct.pack_into('<I', raw, pe.OPTIONAL_HEADER.get_field_absolute_offset('SizeOfImage'),
                     align(section.VirtualAddress + len(content), pe.OPTIONAL_HEADER.SectionAlignment))
    struct.pack_into('<I', raw, pe.OPTIONAL_HEADER.get_field_absolute_offset('CheckSum'), 0)
    return bytes(raw[:start]) + bytes(content).ljust(size, b'\0')
