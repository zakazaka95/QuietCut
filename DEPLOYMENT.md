# QuietCut on Studio Devnet

[Deployed contract](https://explorer-studio-dev.genlayer.com/address/0x1857c3D89f51AD0560909d96d4AaC42Dd28FC6a4) · chain 61997 · two isolated test accounts · zero transaction value

All 4 transactions finalized with accepted consensus.

- [deployment](https://explorer-studio-dev.genlayer.com/tx/0x7855d8a2d373f816f1fdbeaba26b7bc1fae5c6e9e6c6ce49e4f6388c74b9bf74)
- [open_mix](https://explorer-studio-dev.genlayer.com/tx/0xe322c980fb56a670b7071fc547d7b8697461cf298e3b918c4e5a32981d136568)
- [submit_takes](https://explorer-studio-dev.genlayer.com/tx/0x2dac27a61478d815db5ad9610bbbc30e598db2e44e364b2915cb895a4bb20b2e)
- [approve](https://explorer-studio-dev.genlayer.com/tx/0x7ddf0bb1d138da25a2a1ffe4eca6c7d68836f52e354b26e7dbe37a54a2db6b34)

For Studio mix 0, all six takes passed. The shorter opening left room for the full bicycle description. The producer approved the 11-point cut and the playlist returned all three lines at 0, 1600 and 6000 ms.

Read get_mix(0), then call playlist(0, cut_hash) with the stored cut hash.

[Recorded states and readbacks](evidence/basic-demo.json) · [Reproduce with the example](STUDIO-TEST.md)

Source SHA-256 · 16ebb62afcf4c8b0b53535d58efd5ab5d2732db362bd1a14f8fd4f72e84d0cba
