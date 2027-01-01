// AoC 2017 executable: decoded operands only; every original value is checked before any write.
internal const struct nh_type_operand { uintptr_t at; uint32_t before; int count; } k_nh_type_operands[] = {
    {0x004017C1,0x009636AC,0}, // mov eax, dword ptr
    {0x0040702F,0x009636AC,0}, // mov eax, dword ptr
    {0x00429CBC,0x00963BC8,0}, // mov ecx, dword ptr
    {0x0042A5EB,0x009636AC,0}, // mov eax, dword ptr
    {0x0042A5FA,0x009636AC,0}, // mov ecx, dword ptr
    {0x0042A8D1,0x009636AC,0}, // mov eax, dword ptr
    {0x0042AEAF,0x009636AC,0}, // mov edi, dword ptr
    {0x0042DB7C,0x009636AC,0}, // mov dword ptr
    {0x0042DC40,0x00964448,0}, // cmp dword ptr
    {0x0042ED9B,0x009636AC,0}, // mov ebx, 0x9636ac
    {0x0042EDDF,0x00964448,0}, // cmp ebx, 0x964448
    {0x0043D16A,0x009636AC,0}, // cmp dword ptr
    {0x0043D17C,0x009636AC,0}, // cmp dword ptr
    {0x0043D191,0x009636AC,0}, // cmp dword ptr
    {0x0043D1A9,0x009636AC,0}, // cmp dword ptr
    {0x0043D1BE,0x009636AC,0}, // cmp dword ptr
    {0x0043D1D4,0x009636AC,0}, // cmp dword ptr
    {0x0043D1ED,0x009636AC,0}, // cmp dword ptr
    {0x0043D205,0x009636AC,0}, // cmp dword ptr
    {0x0043EDD5,0x009636AC,0}, // mov eax, dword ptr
    {0x0045603C,0x009636AC,0}, // mov eax, dword ptr
    {0x00457B40,0x009636AC,0}, // mov eax, dword ptr
    {0x00457CAA,0x009636AC,0}, // mov eax, dword ptr
    {0x00457EE8,0x009636AC,0}, // mov eax, dword ptr
    {0x00457F30,0x009636AC,0}, // mov eax, dword ptr
    {0x0045807F,0x009636AC,0}, // mov eax, dword ptr
    {0x0045820F,0x009636AC,0}, // mov eax, dword ptr
    {0x0045835F,0x009636AC,0}, // mov eax, dword ptr
    {0x00458D3E,0x009636AC,0}, // mov esi, dword ptr
    {0x00467474,0x009636AC,0}, // mov eax, dword ptr
    {0x00467522,0x009636AC,0}, // mov esi, dword ptr
    {0x00467A1D,0x009636AC,0}, // mov eax, dword ptr
    {0x00467FEC,0x009637B4,0}, // mov eax, dword ptr
    {0x00467FF7,0x00963A6C,0}, // mov eax, dword ptr
    {0x00468239,0x009636AC,0}, // mov edi, dword ptr
    {0x0046889E,0x0096377C,0}, // mov eax, dword ptr
    {0x004692E8,0x009636AC,0}, // mov eax, dword ptr
    {0x004697A1,0x009636AC,0}, // push dword ptr
    {0x00469D7A,0x009636AC,0}, // mov esi, dword ptr
    {0x0046A242,0x009636AC,0}, // mov eax, dword ptr
    {0x0046A24B,0x009636AC,0}, // lea esi,
    {0x0046A868,0x00963A6C,0}, // mov eax, dword ptr
    {0x0046A9F8,0x009636AC,0}, // mov eax, dword ptr
    {0x0046AB44,0x009636AC,0}, // mov eax, dword ptr
    {0x0046AC34,0x009636AC,0}, // mov ebx, dword ptr
    {0x0046AD77,0x009636AC,0}, // mov eax, dword ptr
    {0x0046AFA8,0x009636AC,0}, // mov ecx, dword ptr
    {0x0046B053,0x009636AC,0}, // mov eax, dword ptr
    {0x0046B571,0x009636AC,0}, // mov edi, dword ptr
    {0x0046F1AA,0x009636AC,0}, // lea esi,
    {0x0046F341,0x009636AC,0}, // mov edi, dword ptr
    {0x0046F730,0x0096372C,0}, // mov eax, dword ptr
    {0x0046F87E,0x009636AC,0}, // mov eax, dword ptr
    {0x0046FC8A,0x0096420C,0}, // mov eax, dword ptr
    {0x0046FD08,0x009637B4,0}, // mov eax, dword ptr
    {0x00470FB1,0x009636AC,0}, // mov ecx, dword ptr
    {0x00470FFA,0x0096372C,0}, // mov eax, dword ptr
    {0x0047121C,0x0096372C,0}, // mov eax, dword ptr
    {0x0047150E,0x0096372C,0}, // mov eax, dword ptr
    {0x00473ED5,0x00963938,0}, // mov eax, dword ptr
    {0x00474342,0x0096420C,0}, // mov eax, dword ptr
    {0x00475129,0x009636AC,0}, // mov ecx, dword ptr
    {0x004779B8,0x009636AC,0}, // mov eax, dword ptr
    {0x0047BC71,0x00964240,0}, // mov eax, dword ptr
    {0x0047BF59,0x00964264,0}, // mov eax, dword ptr
    {0x0047EEDC,0x009636AC,0}, // mov eax, dword ptr
    {0x0047F6FE,0x009636AC,0}, // mov eax, dword ptr
    {0x0047F727,0x009636AC,0}, // mov eax, dword ptr
    {0x0047F8D8,0x009636AC,0}, // mov eax, dword ptr
    {0x0047FA85,0x009636AC,0}, // mov eax, dword ptr
    {0x0047FC08,0x009636AC,0}, // mov eax, dword ptr
    {0x00486183,0x009636AC,0}, // mov ecx, dword ptr
    {0x0048A781,0x009636AC,0}, // mov eax, dword ptr
    {0x0048A846,0x009636AC,0}, // mov ecx, dword ptr
    {0x0048ACB0,0x009636AC,0}, // cmp dword ptr
    {0x0048AD7E,0x009636AC,0}, // mov ecx, dword ptr
    {0x0048AF10,0x009636AC,0}, // mov eax, dword ptr
    {0x0048AF95,0x009636AC,0}, // mov ecx, dword ptr
    {0x0048B2EF,0x009636AC,0}, // mov eax, dword ptr
    {0x0048BE8B,0x009636AC,0}, // mov eax, dword ptr
    {0x0048D0C2,0x009636AC,0}, // mov esi, dword ptr
    {0x0048FCBB,0x0096372C,0}, // mov eax, dword ptr
    {0x00491D63,0x009636AC,0}, // mov edi, dword ptr
    {0x00491DA2,0x00000367,1}, // cmp dword ptr
    {0x0049371C,0x009636AC,0}, // mov eax, dword ptr
    {0x004938C3,0x009636AC,0}, // mov eax, dword ptr
    {0x00493F0D,0x009636AC,0}, // push dword ptr
    {0x00493F9B,0x009636AC,0}, // mov eax, dword ptr
    {0x0049405B,0x009636AC,0}, // mov ecx, dword ptr
    {0x004940B3,0x009636AC,0}, // mov ecx, dword ptr
    {0x0049435C,0x009636AC,0}, // mov eax, dword ptr
    {0x004946E6,0x009636AC,0}, // mov eax, dword ptr
    {0x0049492D,0x009636AC,0}, // mov eax, dword ptr
    {0x00494A59,0x009636AC,0}, // mov eax, dword ptr
    {0x00494A9F,0x009636AC,0}, // mov eax, dword ptr
    {0x00494B6E,0x009636AC,0}, // mov eax, dword ptr
    {0x00494BDD,0x009636AC,0}, // mov ecx, dword ptr
    {0x00494D14,0x009636AC,0}, // mov eax, dword ptr
    {0x00494FBB,0x009636AC,0}, // mov eax, dword ptr
    {0x00495012,0x009636AC,0}, // mov ecx, dword ptr
    {0x00495A9A,0x009636AC,0}, // mov eax, dword ptr
    {0x00495BBF,0x009636AC,0}, // mov edi, dword ptr
    {0x00497012,0x009636AC,0}, // mov eax, dword ptr
    {0x00497041,0x009636AC,0}, // mov eax, dword ptr
    {0x00497AFF,0x009636AC,0}, // mov esi, dword ptr
    {0x00497E0D,0x009636AC,0}, // mov esi, dword ptr
    {0x00498154,0x009636AC,0}, // mov eax, dword ptr
    {0x004981C4,0x009636AC,0}, // mov esi, dword ptr
    {0x004982DC,0x009636AC,0}, // mov eax, dword ptr
    {0x00498347,0x009636AC,0}, // mov esi, dword ptr
    {0x0049845B,0x009636AC,0}, // mov eax, dword ptr
    {0x004984C6,0x009636AC,0}, // mov esi, dword ptr
    {0x004985DA,0x009636AC,0}, // mov eax, dword ptr
    {0x00498630,0x009636AC,0}, // mov esi, dword ptr
    {0x004988FB,0x009636AC,0}, // mov eax, dword ptr
    {0x00498A3B,0x009636AC,0}, // mov esi, dword ptr
    {0x00498D0D,0x009636AC,0}, // mov esi, dword ptr
    {0x00498FDB,0x009636AC,0}, // mov esi, dword ptr
    {0x004992F7,0x009636AC,0}, // mov esi, dword ptr
    {0x0049967B,0x00964230,0}, // mov eax, dword ptr
    {0x00499710,0x009636B0,0}, // mov eax, dword ptr
    {0x004999FC,0x00963A0C,0}, // mov eax, dword ptr
    {0x00499CD5,0x00963940,0}, // mov ecx, dword ptr
    {0x00499FA3,0x009638A4,0}, // mov ecx, dword ptr
    {0x0049A4B2,0x009636AC,0}, // mov esi, dword ptr
    {0x0049B572,0x009636AC,0}, // mov eax, dword ptr
    {0x0049B6A9,0x009636AC,0}, // mov eax, dword ptr
    {0x0049B6E8,0x009636AC,0}, // mov ecx, dword ptr
    {0x0049B8DD,0x009636AC,0}, // mov eax, dword ptr
    {0x0049BF8A,0x009636AC,0}, // mov esi, dword ptr
    {0x0049D08B,0x009636AC,0}, // mov eax, dword ptr
    {0x0049D483,0x009636AC,0}, // mov eax, dword ptr
    {0x0049D6E6,0x0096372C,0}, // mov eax, dword ptr
    {0x0049E839,0x009636AC,0}, // mov eax, dword ptr
    {0x0049E9E9,0x009636AC,0}, // mov eax, dword ptr
    {0x004AEBA0,0x009636AC,0}, // mov ecx, dword ptr
    {0x004B00DF,0x009636AC,0}, // mov edi, dword ptr
    {0x004B124C,0x009636AC,0}, // mov ecx, dword ptr
    {0x004B1849,0x009636AC,0}, // mov eax, dword ptr
    {0x004B280E,0x009636AC,0}, // mov edi, dword ptr
    {0x004B4D65,0x009636AC,0}, // mov edi, dword ptr
    {0x004B515A,0x009636AC,0}, // push dword ptr
    {0x004B5262,0x009636AC,0}, // mov eax, dword ptr
    {0x004BC1CE,0x009636AC,0}, // mov eax, dword ptr
    {0x004BF5C2,0x00000367,1}, // mov eax, 0x367
    {0x004BF5E2,0x009636AC,0}, // mov edi, dword ptr
    {0x004C1581,0x00000367,1}, // cmp eax, 0x367
    {0x004C158A,0x009636AC,0}, // cmp dword ptr
    {0x004C15D2,0x00000367,1}, // cmp eax, 0x367
    {0x004C15DB,0x009636AC,0}, // cmp dword ptr
    {0x004C4A6E,0x009636AC,0}, // mov eax, dword ptr
    {0x004D4287,0x009636AC,0}, // mov eax, dword ptr
    {0x004D52FC,0x009636AC,0}, // mov eax, dword ptr
    {0x004DB94C,0x009636AC,0}, // mov eax, dword ptr
    {0x004DBAE5,0x009636AC,0}, // mov eax, dword ptr
    {0x005123DA,0x009636AC,0}, // mov eax, dword ptr
    {0x0052BA97,0x009636AC,0}, // mov esi, dword ptr
    {0x00536E65,0x00000367,1}, // cmp esi, 0x367
    {0x00536EC5,0x009636AC,0}, // mov eax, dword ptr
    {0x0053869D,0x00000367,1}, // cmp dword ptr
    {0x005386E5,0x00000367,1}, // push 0x367
    {0x0053A49D,0x00000367,1}, // cmp dword ptr
    {0x00560A67,0x00963A28,0}, // mov esi, dword ptr
    {0x005624A1,0x00000367,1}, // cmp edi, 0x367
    {0x0056269F,0x009636AC,0}, // mov edi, dword ptr
    {0x00562927,0x009636AC,0}, // mov eax, dword ptr
    {0x00563860,0x009636AC,0}, // mov eax, dword ptr
    {0x005639EF,0x009636AC,0}, // mov eax, dword ptr
    {0x00563A6E,0x009636AC,0}, // mov edi, dword ptr
    {0x00563C34,0x009636AC,0}, // mov eax, dword ptr
    {0x00563C7D,0x009636AC,0}, // mov edx, dword ptr
    {0x00563D77,0x00000367,1}, // cmp eax, 0x367
    {0x00563DBE,0x00000367,1}, // cmp eax, 0x367
    {0x00563DE6,0x00000367,1}, // cmp eax, 0x367
    {0x00563E0A,0x00000367,1}, // cmp eax, 0x367
    {0x00563E2E,0x00000367,1}, // cmp eax, 0x367
    {0x00563E52,0x00000367,1}, // cmp eax, 0x367
    {0x00563E76,0x00000367,1}, // cmp eax, 0x367
    {0x00564FBC,0x009636AC,0}, // mov eax, dword ptr
    {0x0056573E,0x0096372C,0}, // mov edx, dword ptr
    {0x00565749,0x00963E2C,0}, // mov edx, dword ptr
    {0x00565792,0x0096372C,0}, // mov edx, dword ptr
    {0x0056579D,0x00963E2C,0}, // mov edx, dword ptr
    {0x005659BC,0x00000367,1}, // push 0x367
    {0x005659CF,0x009636AC,0}, // cmp dword ptr
    {0x005659D5,0x009636AC,0}, // lea ebp,
    {0x00565BB2,0x00000367,1}, // mov dword ptr
    {0x00565D7F,0x009636AC,0}, // mov eax, 0x9636ac
    {0x00565D8E,0x00964448,0}, // cmp eax, 0x964448
    {0x00565DAB,0x009636AC,0}, // push dword ptr
    {0x00565E03,0x00000367,1}, // cmp eax, 0x367
    {0x0056644C,0x009636AC,0}, // mov eax, 0x9636ac
    {0x0056645B,0x00964448,0}, // cmp eax, 0x964448
    {0x00566478,0x009636AC,0}, // push dword ptr
    {0x005664D0,0x00000367,1}, // cmp eax, 0x367
    {0x00566BA6,0x009636AC,0}, // mov eax, 0x9636ac
    {0x00566BB5,0x00964448,0}, // cmp eax, 0x964448
    {0x00566BD2,0x009636AC,0}, // push dword ptr
    {0x00566C2A,0x00000367,1}, // cmp eax, 0x367
    {0x0056736A,0x009636AC,0}, // mov eax, 0x9636ac
    {0x00567379,0x00964448,0}, // cmp eax, 0x964448
    {0x00567396,0x009636AC,0}, // push dword ptr
    {0x005673EE,0x00000367,1}, // cmp eax, 0x367
    {0x00567C5F,0x00000367,1}, // cmp eax, 0x367
    {0x00567C82,0x00000367,1}, // cmp eax, 0x367
    {0x00567D05,0x009636AC,0}, // mov ecx, dword ptr
    {0x00567E17,0x009636AC,0}, // mov ecx, dword ptr
    {0x00568839,0x009636AC,0}, // push dword ptr
    {0x00569682,0x009636AC,0}, // mov eax, dword ptr
    {0x00569AF9,0x00000367,1}, // cmp dword ptr
    {0x0056B409,0x009636AC,0}, // mov eax, dword ptr
    {0x0056B5E2,0x009636AC,0}, // mov ecx, dword ptr
    {0x0056B5FE,0x00000367,1}, // cmp eax, 0x367
    {0x0056B621,0x00000367,1}, // cmp eax, 0x367
    {0x0056B668,0x009636AC,0}, // mov esi, dword ptr
    {0x0056C4C3,0x009636AC,0}, // mov eax, dword ptr
    {0x0056C519,0x009636AC,0}, // mov eax, dword ptr
    {0x0056C742,0x009636AC,0}, // mov eax, dword ptr
    {0x0056C7BE,0x009636AC,0}, // mov eax, dword ptr
    {0x00572535,0x009636AC,0}, // cmp dword ptr
    {0x005725F3,0x009636AC,0}, // cmp dword ptr
    {0x00572671,0x009636AC,0}, // mov esi, dword ptr
    {0x00575FE3,0x009636AC,0}, // mov ebx, dword ptr
    {0x00580547,0x009636AC,0}, // mov ecx, dword ptr
    {0x0058089C,0x009636AC,0}, // mov ecx, dword ptr
    {0x005808E8,0x009636AC,0}, // mov ecx, dword ptr
    {0x0058B091,0x009636AC,0}, // mov ecx, dword ptr
    {0x0058D6B2,0x009636AC,0}, // mov edi, dword ptr
    {0x0058D8F3,0x009636AC,0}, // mov eax, dword ptr
    {0x0058D989,0x009636AC,0}, // mov eax, dword ptr
    {0x0058DA1C,0x009636AC,0}, // mov eax, dword ptr
    {0x00591EC7,0x009636AC,0}, // mov eax, dword ptr
    {0x00591EF9,0x00000367,1}, // cmp dword ptr
    {0x00591F7F,0x009636AC,0}, // mov eax, dword ptr
    {0x00593330,0x009636AC,0}, // mov eax, dword ptr
    {0x00593358,0x009636AC,0}, // mov eax, dword ptr
    {0x00597E64,0x009636AC,0}, // mov eax, dword ptr
    {0x00597ED9,0x009636AC,0}, // mov eax, dword ptr
    {0x005987D0,0x009636AC,0}, // mov eax, dword ptr
    {0x00598801,0x009636AC,0}, // mov eax, dword ptr
    {0x00598EBC,0x009636AC,0}, // mov eax, dword ptr
    {0x00598EED,0x009636AC,0}, // mov eax, dword ptr
    {0x00599C7E,0x009636AC,0}, // mov eax, dword ptr
    {0x00599C99,0x009636AC,0}, // mov eax, dword ptr
    {0x00599CD1,0x009636AC,0}, // mov eax, dword ptr
    {0x00599D8F,0x009636AC,0}, // mov eax, dword ptr
    {0x00599DA1,0x009636AC,0}, // mov ecx, dword ptr
    {0x00599DF2,0x009636AC,0}, // mov eax, dword ptr
    {0x00599E0E,0x009636AC,0}, // mov eax, dword ptr
    {0x00599E4C,0x009636AC,0}, // mov eax, dword ptr
    {0x00599E5E,0x009636AC,0}, // mov ecx, dword ptr
    {0x0059A6CF,0x009636AC,0}, // mov eax, dword ptr
    {0x0059C417,0x009636AC,0}, // mov eax, dword ptr
    {0x0059C454,0x009636AC,0}, // mov ebx, dword ptr
    {0x0059C726,0x009636AC,0}, // mov dword ptr
    {0x0059C7D1,0x00964448,0}, // cmp dword ptr
    {0x005A7A8E,0x009636AC,0}, // mov ebx, dword ptr
    {0x005A8E22,0x009636AC,0}, // mov edi, dword ptr
    {0x005A96A3,0x009636AC,0}, // mov edi, dword ptr
    {0x005A9906,0x009636AC,0}, // mov edi, dword ptr
    {0x005AA145,0x009636AC,0}, // mov eax, dword ptr
    {0x005AC819,0x009636AC,0}, // cmp dword ptr
    {0x005AC84A,0x009636AC,0}, // mov eax, dword ptr
    {0x005B2B00,0x009636AC,0}, // cmp dword ptr
    {0x005BBAA6,0x009636AC,0}, // mov eax, dword ptr
    {0x005BC176,0x009636AC,0}, // mov eax, dword ptr
    {0x005BCAA2,0x009636AC,0}, // mov edi, dword ptr
    {0x005BD2A2,0x009636AC,0}, // mov esi, dword ptr
    {0x005BEB68,0x009636AC,0}, // mov eax, dword ptr
    {0x005C259E,0x009636AC,0}, // mov esi, dword ptr
    {0x005C25F2,0x009636AC,0}, // mov esi, dword ptr
    {0x005C268B,0x009636AC,0}, // mov ecx, dword ptr
    {0x005C606E,0x009636AC,0}, // mov eax, dword ptr
    {0x005C6087,0x009636AC,0}, // mov esi, dword ptr
    {0x005C6BFB,0x009636AC,0}, // mov dword ptr
    {0x005C6D04,0x00964448,0}, // cmp dword ptr
    {0x005C758F,0x009636AC,0}, // mov eax, dword ptr
    {0x005CAA27,0x009636AC,0}, // mov esi, dword ptr
    {0x005CAB0D,0x009636AC,0}, // mov edi, dword ptr
    {0x005CABDF,0x009636AC,0}, // mov esi, dword ptr
    {0x005CADD3,0x009636AC,0}, // mov ebx, dword ptr
    {0x005CAF25,0x009636AC,0}, // mov eax, dword ptr
    {0x005CBF59,0x00000367,1}, // cmp eax, 0x367
    {0x005CBF62,0x009636AC,0}, // mov eax, dword ptr
    {0x005CC070,0x009636AC,0}, // mov eax, dword ptr
    {0x005CC21E,0x009636AC,0}, // mov eax, dword ptr
    {0x005CC653,0x009636AC,0}, // mov eax, dword ptr
    {0x005CC692,0x009636AC,0}, // mov eax, dword ptr
    {0x005CF053,0x009636AC,0}, // mov ecx, dword ptr
    {0x005CF768,0x009636AC,0}, // mov eax, dword ptr
    {0x005F27A4,0x009636AC,0}, // mov eax, dword ptr
    {0x005F3BD5,0x009636AC,0}, // cmp dword ptr
    {0x005F3C32,0x009636AC,0}, // cmp dword ptr
    {0x005F5FEC,0x009636AC,0}, // mov eax, dword ptr
    {0x005F6085,0x009636AC,0}, // mov eax, dword ptr
    {0x005F60C7,0x009636AC,0}, // cmp dword ptr
    {0x005F6350,0x00963ABC,0}, // mov ecx, dword ptr
    {0x005F6E4E,0x009636AC,0}, // mov ecx, dword ptr
    {0x005F6EC1,0x009636AC,0}, // mov ecx, dword ptr
    {0x005FCEB9,0x009636AC,0}, // mov eax, dword ptr
    {0x005FD926,0x009636AC,0}, // mov ecx, dword ptr
    {0x005FDA39,0x009636AC,0}, // mov eax, dword ptr
    {0x005FDD9A,0x009636AC,0}, // mov ecx, dword ptr
    {0x005FDDFC,0x009636AC,0}, // mov eax, dword ptr
    {0x005FDE24,0x00963E2C,0}, // mov edi, dword ptr
    {0x005FEAD0,0x009636AC,0}, // mov eax, dword ptr
    {0x005FFC1F,0x009636AC,0}, // mov eax, dword ptr
    {0x00603630,0x009636AC,0}, // mov eax, dword ptr
    {0x00604287,0x00963A6C,0}, // mov ebx, dword ptr
    {0x00604293,0x009636AC,0}, // mov esi, dword ptr
    {0x006043AB,0x009636AC,0}, // mov ebx, dword ptr
    {0x0060471F,0x009636AC,0}, // mov eax, dword ptr
    {0x00604BC1,0x009637B4,0}, // mov eax, dword ptr
    {0x0060B7DF,0x009636AC,0}, // mov edi, dword ptr
    {0x0060BE77,0x009636AC,0}, // mov eax, dword ptr
    {0x006108A4,0x009636AC,0}, // mov eax, dword ptr
    {0x00613946,0x00964230,0}, // mov esi, dword ptr
    {0x0061E1E3,0x009636AC,0}, // mov eax, dword ptr
    {0x0061F3AC,0x009636AC,0}, // mov eax, dword ptr
    {0x00626C68,0x009636AC,0}, // mov eax, dword ptr
    {0x006271A8,0x009636AC,0}, // mov edx, dword ptr
    {0x00631055,0x009642D0,0}, // mov ebx, dword ptr
    {0x00632CB4,0x009636AC,0}, // mov esi, dword ptr
    {0x00632E72,0x00963A6C,0}, // mov esi, dword ptr
    {0x00633407,0x00000367,1}, // cmp esi, 0x367
    {0x00634431,0x009636AC,0}, // mov ecx, dword ptr
    {0x00634EF5,0x009636AC,0}, // mov esi, 0x9636ac
    {0x00634F2B,0x00964448,0}, // cmp esi, 0x964448
    {0x0063593E,0x00000367,1}, // mov ecx, 0x367
    {0x00635943,0x009636AC,0}, // mov edi, 0x9636ac
    {0x00635EE4,0x009636AC,0}, // mov dword ptr
    {0x00635F14,0x009636AC,0}, // mov ecx, dword ptr
    {0x00635F2E,0x009636AC,0}, // mov ecx, dword ptr
    {0x00635F48,0x009636AC,0}, // mov ecx, dword ptr
    {0x00635F62,0x009636AC,0}, // mov ecx, dword ptr
    {0x00635F7C,0x009636AC,0}, // mov ecx, dword ptr
    {0x00635F96,0x009636AC,0}, // mov eax, dword ptr
    {0x00636ABC,0x009636AC,0}, // mov dword ptr
    {0x00636B3A,0x009636AC,0}, // mov ecx, dword ptr
    {0x00636B44,0x009636AC,0}, // lea esi,
    {0x00639561,0x009636AC,0}, // mov edi, dword ptr
    {0x0063A1CA,0x009636AC,0}, // mov eax, dword ptr
    {0x0063A1E6,0x009636AC,0}, // mov eax, dword ptr
    {0x0064142E,0x00964398,0}, // mov eax, dword ptr
    {0x00643982,0x009636AC,0}, // mov eax, dword ptr
    {0x00644C8D,0x009636AC,0}, // mov ebx, dword ptr
    {0x00645307,0x00963758,0}, // mov eax, dword ptr
    {0x0064531B,0x00963738,0}, // mov edx, dword ptr
    {0x0064534D,0x00963750,0}, // mov eax, dword ptr
    {0x00645363,0x00963758,0}, // mov eax, dword ptr
    {0x006453E8,0x0096377C,0}, // mov eax, dword ptr
    {0x006453FC,0x00964194,0}, // mov edx, dword ptr
    {0x00645437,0x0096377C,0}, // mov eax, dword ptr
    {0x0064BA4F,0x0096377C,0}, // mov eax, dword ptr
    {0x0064EA3F,0x00963758,0}, // mov ebx, dword ptr
    {0x0064EA9C,0x009636F0,0}, // mov ebx, dword ptr
    {0x0064EAA4,0x009636E8,0}, // mov ebx, dword ptr
    {0x0064EAAC,0x009636D4,0}, // mov ebx, dword ptr
    {0x0064EAE3,0x009638D8,0}, // mov ebx, dword ptr
    {0x0064EAEB,0x009638D0,0}, // mov ebx, dword ptr
    {0x0064EAF3,0x00963708,0}, // mov ebx, dword ptr
    {0x0064EAFB,0x00963704,0}, // mov ebx, dword ptr
    {0x0064EB1D,0x009636B0,0}, // mov ebx, dword ptr
    {0x0064F28C,0x009636AC,0}, // mov eax, dword ptr
    {0x0064F51D,0x009636AC,0}, // mov esi, dword ptr
    {0x00656DC6,0x009636AC,0}, // mov eax, dword ptr
    {0x00658BF6,0x009636AC,0}, // mov eax, dword ptr
    {0x0066292A,0x009636AC,0}, // mov dword ptr
    {0x00662A75,0x00964444,0}, // cmp dword ptr
    {0x00662BFF,0x00000367,1}, // mov dword ptr
    {0x0066538C,0x009636AC,0}, // cmp dword ptr
    {0x006664E1,0x009636AC,0}, // mov ecx, dword ptr
    {0x006665BE,0x009636AC,0}, // cmp dword ptr
    {0x0066E34F,0x009636AC,0}, // mov eax, dword ptr
    {0x0066EEDE,0x009636AC,0}, // mov ecx, dword ptr
    {0x0066EF2B,0x009636AC,0}, // mov eax, dword ptr
    {0x0066F218,0x009636AC,0}, // mov edi, dword ptr
    {0x00682412,0x009636AC,0}, // cmp dword ptr
    {0x00684C12,0x00000367,1}, // cmp eax, 0x367
    {0x00684C1F,0x009636AC,0}, // mov eax, dword ptr
    {0x00685132,0x00000367,1}, // cmp eax, 0x367
    {0x00685148,0x009636AC,0}, // mov eax, dword ptr
    {0x00685343,0x00000367,1}, // cmp eax, 0x367
    {0x00685350,0x009636AC,0}, // mov eax, dword ptr
    {0x00686F33,0x009636AC,0}, // mov dword ptr
    {0x0068700B,0x00964448,0}, // cmp dword ptr
    {0x00687CF6,0x009636AC,0}, // mov ecx, dword ptr
    {0x006885F4,0x00000367,1}, // cmp edi, 0x367
    {0x00688643,0x009636AC,0}, // mov edi, dword ptr
    {0x005CB840,0x00000367,1}, // cmp eax, 871
    {0x004028F0,0x00000366,1}, // cmp edi, last type
    {0x0052BB10,0x00000366,1}, // cmp loop, last type
    {0x00597565,0x00000366,1}, // push last type
    {0x00659C70,0x00000366,1}, // push last type
    {0x00565A11,0x00000D9C,2}, // cmp edi, type-stats bytes
    {0x00567C50,0x00000D9C,2}, // cmp edi, type-stats bytes
};
