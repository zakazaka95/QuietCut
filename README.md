# QuietCut

[Live contract](https://explorer-studio-dev.genlayer.com/address/0x1857c3D89f51AD0560909d96d4AaC42Dd28FC6a4) · [Finalized transactions](DEPLOYMENT.md) · [Demo data](evidence/basic-demo.json)

Audio descriptions must fit between lines of dialogue. A longer recording of the first scene can crowd out a much more important description a few seconds later. QuietCut selects one faithful take per cue and returns an ordered, gap-safe playlist.

## Who supplies what

A producer fixes silent windows, scene notes, required facts, cue windows and an editorial priority for each preferred take. A named narrator supplies exactly two transcript and duration pairs per cue against that sheet hash. Each cue is mandatory. Index 0 is preferred, index 1 is the fallback.

Validators independently compare each transcript to the supplied scene and required fact. The allowed labels are OK, OMITTED, INVENTED and UNCLEAR. Neither timings nor priorities appear in the model input. The comparison covers the full label map, prompt fingerprint and commitment to all scene, transcript, timing and account data.

## Scheduling rule

For up to six cues the contract checks up to 64 combinations. In a fixed combination it places each take at the earliest possible time in one gap and its own cue window, after the previous take. Delaying a take can only shrink the remaining space. All windows are half-open in milliseconds, so adjacent clips can touch. A take cannot straddle two gaps.

Among complete schedules made of OK takes it maximizes the sum of preferred-take priorities. Ties prefer the earliest finish, then the lexicographically smallest take-index sequence. The example lets the first two cues share 4 seconds. Choosing the fallback first saves room for the higher-priority bicycle description. The last cue starts at 6 seconds after the dialogue.

If only an uncertain take could make a full cut possible, the record says REVIEW. If even that fails, it says NO_FIT. Neither exposes a playable plan. A READY schedule needs a producer signature on its exact cut hash before a reader can request the playlist.

## Scope

One to ten ordered silent gaps, at most one hour of footage and priorities from 1 to 100. Scene, focus and line allow 300, 150 and 240 UTF-8 bytes each. Complete prompts must fit 12,288 bytes. The parties supply timing, text and scene evidence. A playback system must separately verify the audio files, the real silence and the timing measurements.

## Check it locally

Run `python -B test_contract.py -v` with Python 3.12 in this directory. The tests run the contract with in-memory storage, controlled model outputs and independent leader and validator calls. They check the decision logic. They do not establish model accuracy or live consensus.

[Contract source](QuietCut.py) · [Example](example.json) · [Studio walkthrough](STUDIO-TEST.md) · [GenLayer prompt API](https://docs.genlayer.com/developers/intelligent-contracts/features/calling-llms)
