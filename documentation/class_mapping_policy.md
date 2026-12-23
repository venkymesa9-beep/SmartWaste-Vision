# SmartWaste Vision - Class Mapping Policy

## Target classes
0: cardboard
1: glass
2: metal
3: paper
4: plastic
5: trash

## Candidate mappings

| Source class | Target class | Status |
|---|---|---|
| GlassBottle | glass | Candidate |
| MetalCans | metal | Candidate |
| PlasticBag | plastic | Candidate |
| PlasticBottle | plastic | Candidate |
| PlasticCup | plastic | Conditional |
| PaperCup | paper | Conditional |
| PaperCARDBOAD | paper/cardboard | Manual separation required |
| CigaretteButt | trash | Approved |
| OrganicWaste | trash | Approved |
| waste | trash | Approved, subject to annotation review |

## Trash definition
Trash includes cigarette butts, organic waste (food and vegetable scraps), and miscellaneous unidentified waste.

## Rules
- Preserve the original source dataset.
- Never map PaperCARDBOAD to both paper and cardboard automatically.
- Review ambiguous material labels manually.
- Do not train on unapproved mappings.
- Preserve polygon coordinates when converting approved annotations.
