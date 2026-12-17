"""Generate deterministic synthetic FASTAs for interface demonstrations."""
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
RNG = random.Random(42)
DNA = 'ACGT'


def random_dna(length: int) -> str:
    return ''.join(RNG.choice(DNA) for _ in range(length))


def reverse_complement(sequence: str) -> str:
    return sequence.translate(str.maketrans('ACGT', 'TGCA'))[::-1]


def write(path: str, records: list[tuple[str, str]]) -> None:
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('w', encoding='utf-8') as handle:
        for name, sequence in records:
            handle.write(f'>{name}\n')
            for offset in range(0, len(sequence), 80):
                handle.write(sequence[offset:offset + 80] + '\n')


def main() -> None:
    target = list(random_dna(1200))
    off1 = random_dna(350)
    off1 = off1[:70] + ''.join(target[400:460]) + off1[130:]
    off2 = random_dna(350)
    off2 = off2[:90] + reverse_complement(''.join(target[200:230])) + off2[120:]
    secondary = random_dna(450)
    secondary = secondary[:80] + ''.join(target[800:1050]) + secondary[330:]

    control = random_dna(1000)
    bee = random_dna(900)
    bee = bee[:100] + ''.join(control[100:800]) + bee[800:]

    write('data/targets/demo_target_SfCHI.fasta', [('demo_SfCHI', ''.join(target))])
    write('data/targets/demo_control_tubulin.fasta', [('demo_tubulin', control)])
    write(
        'data/offtarget/demo_apis_mellifera.fasta',
        [
            ('demo_Apis_shared_sense', off1),
            ('demo_Apis_shared_antisense', off2),
            ('demo_Apis_tubulin_ortholog', bee),
            ('demo_Apis_background', random_dna(250)),
        ],
    )
    write('data/secondary/demo_helicoverpa_armigera.fasta', [('demo_H_armigera', secondary)])
    print('Dados sintéticos criados em data/.')


if __name__ == '__main__':
    main()
