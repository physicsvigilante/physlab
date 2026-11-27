# Multiagent Framework v0.2 Provenance

This directory contains an exact, unmodified copy of the five portable playbook files of **Multiagent Framework v0.2**, recovered directly from GitHub with zero edits and relative links preserved.

- **Source repository:** `https://github.com/physicsvigilante/multiagent`
- **Tag:** `framework-v0.2`
- **Commit SHA:** `dd091fed2c1efdc398ec1c8124283e374f029e55`
- **Tree SHA:** `5e2bcb45b5e62b9b7946ab6ac18f1cd0af1287e8`
- **Commit date:** `2026-11-25T14:03:36Z`
- **Commit subject:** `Close remaining Review A findings A2 and A3 (Row B reset window/example & live T3 setup precedence)`
- **Excluded non-portable repository history files:** `DESIGN-HANDOFF.md`, `DESIGN-V0.2.md` (sit outside the five-file portable adoption copy per `README.md`).

## Verified File Integrity

| File | Bytes | Git Blob SHA-1 (GitHub & Local Verified) | SHA-256 |
| --- | ---: | --- | --- |
| `README.md` | 10,704 | `709683c6313d916ae84e9de499afd4860bdb0e2e` | `f1010e2ca1d3103324bf50c5a00a115bf32261656632e397b67641527161d141` |
| `TEMPLATES.md` | 31,507 | `093e3e27fe34653b924840e211004ded9e9f6912` | `bc5a84adc27ea0ae7ba4aff92495c334af9652d3607331fa44511be2232b1bef` |
| `REVIEW-RECOVERY.md` | 40,631 | `f7a6d015b34cba73585b03d8f32098ab7232f45e` | `860c502398e78a90b7ae1b7b1386199952acc609cb9dcce27edba7f8685792b3` |
| `T3.md` | 18,380 | `7da14152fa93a82d8c6bf03953f245888cacaca1` | `29d1ed2e7c30de2dbd68561ac1836e5f145ad7d8ecd9cfe5d420160a5fc4822e` |
| `QUALIFICATION-EVIDENCE.md` | 28,947 | `c0dd089979d13220a2648e7861aa6c1f47ff4ff7` | `1bdf495815ec9d63d9392d5827cffebe51283ac6835eb799b4fdb84918017db7` |

## Verification Command

```powershell
foreach ($f in @('README.md','TEMPLATES.md','REVIEW-RECOVERY.md','T3.md','QUALIFICATION-EVIDENCE.md')) {
  $p = "framework/$f"
  "{0,-28} blob={1} sha256={2}" -f $f, (git hash-object --no-filters $p), ((Get-FileHash -Algorithm SHA256 $p).Hash.ToLower())
}
```
