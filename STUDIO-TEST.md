# Studio walkthrough

Deploy `QuietCut.py` with no arguments. Use two different test accounts A and B and zero transaction value. Let `e` denote [example.json](example.json). Substitute the real address of B and the returned IDs and hashes. `JSON.stringify` denotes the string value to paste in a JSON text argument. The sample labels and expected results are for comparison only.

1. A calls `open_mix(B, JSON.stringify(e.sheet))`. Fetch `get_mix(id).hash`.
2. B calls `submit_takes(id, hash, JSON.stringify(e.takes))`. Expect six OK labels, READY and 11 priority points. Inspect the three slots.
3. A calls `approve(id, cut_hash)` with `get_mix(id).cut_hash`. Verify that `playlist(id, cut_hash)` returns takes 1, 0 and 0 in order at [0,1600), [1600,4000), [6000,8200).

Wait for each write to finalize before reading its effects. Save the source, deployment address, transaction links, observed decisions and final read. If the live result differs, report it accurately and inspect the stored labels before proceeding.
