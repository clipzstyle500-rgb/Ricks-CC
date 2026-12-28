# Bridge v6: check of every request from this session (2026-12-22)

Every request the user made in this session was checked against the bridge video. Status:
- ✅ done in v6
- 🔧 fixed now (v6c)
- ⏳ waiting (outside our control)
- — not for this video

## Look and characters
| Request (user words, short) | Status |
|---|---|
| White face, bright, no grey ("face look ricks clips light") | ✅ emission cards, face L ~90; check again on the final frames |
| Character build like Ricks; head shape 6; arms and hands 2B; bent knees | ✅ |
| Character turning, 3D look ("no character turning") | ✅ v6 head turns on ALL characters (face slide, hat tilt, 6 eased frames, blink) |
| "Some characters look paper standing, no turn or do nothing" | ✅ idle life for all: blinks, breathing bob, sway, arm swing, gestures, chatting |
| Villagers on the banks were still flat pictures (found in this check) | 🔧 replaced by 12 live townspeople with head turns and idle life (Farmer, Traveller, Sailor and 2 plain villagers, brown hair, never Rio's green hair) |
| Dress colours good, not too bright, details (straps, belt) | ✅ red coat 4, white X straps, hat 7; dress brightness lowered earlier |
| Every scene a unique dress | ✅ soldiers (red), officer (blue), villagers (5 different) |
| More people, crowds the right size | ✅ 72 soldiers plus 12 villagers on the banks; close scenes have 1–6 people |
| No names, letters or logos; blank signs and banners | ✅ |
| 1831 period: no hard hats | ✅ (Builder costume not used) |
| Shadows follow the sun; no box shadows | ✅ |

## Camera and edit
| Request | Status |
|---|---|
| Real 3D camera travel, no slideshow | ✅ every frame rendered in Blender |
| "Must Ricks Clips 14 video style camera travel" | ✅ travels 18+18 eased frames, switch at peak speed, no shake, no motion blur, rolls only on big moments |
| Keep the camera still during a dissolve (14-video rule) | 🔧 the first 6 frames after a dissolve now hold still |
| Shot sizes like Ricks (fewer far shots) | ✅ shots 4, 8, 9, 16, 20 and 25 moved closer; dusk shot re-framed |
| About 10 % inserts | 🔧 "left, right, left, right" is now a plank-level insert of the boots stamping (inserts: bolt + boots) |
| Scene by scene, Ricks style, loop | ✅ the hook (bridge falls) and the ending (it might march with you) loop |
| No flicker or blur | ⏳ check on the final video (stills + strip) |

## Sound
| Request | Status |
|---|---|
| SFX on actions, not transitions | ✅ |
| Background noise clear | ✅ ambience beds removed |
| Loudness like Ricks (−14 LUFS) | ✅ |
| Voice like Ricks / "voice check look bad" | ✅ raised to 198 Hz (was 165 Hz), formants kept. ⏳ A fresh, livelier ElevenLabs take when their server accepts it (refused twice today) |
| Music level | 🔧 music now about 20 dB under the voice (hits 17–25 dB; it was 16 dB) |
| Captions off until asked | ✅ |

## Process rules
| Request | Status |
|---|---|
| Strict rules: never repeat a mistake; good = keep, bad = delete | ✅ `USER_RULES.md`, read every session (`CLAUDE.md`) |
| Fast render with other sessions | ✅ 3 helper sessions plus this machine |
| Old videos the user called bad (Milo test clip, first pilots video, bridge v4 slideshow) | ⏳ waiting for the user's yes to delete |
