## What and why

<!-- Describe the change and its motivation. -->

## Checklist

- [ ] `dotnet build DraculasCastleFix.slnx` and `dotnet test --solution DraculasCastleFix.slnx` pass
- [ ] New fix: an `IFix` declaring its `Expected` fields, and its entry in `docs/FIXES.md` (cause, proof, in-game test)
- [ ] If the patch changes: `build` and `verify` pass locally and `dist/` is regenerated
- [ ] No ITM, no change outside the targeted fields, no asset or script of the original mod redistributed
- [ ] `.github/CHANGELOG.md` updated
