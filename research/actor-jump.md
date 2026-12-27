# Actor Jump and support physics

[Quick guide](https://snaildev99.github.io/oot/actor-jump/)

Full PC game, 1.1.1. Aim the Fairy Ocarina camera down, cancel with ZL + B and use a centered ZL + X one frame later. B+0 denotes the cancel sample. Heights below measure rise of the feet. Starting yaw differs across objects.

## Surface controls

| Support | Ordinary rise | Collision layer | Diagnostic rise with changed layer |
|---|---:|---|---:|
| Kokiri Sword chest | 4.9684 m | GroundObject | 0.5600 m on Object |
| Liftable Kokiri rock | 0.5600 m | Object | 4.9684 m on GroundObject |
| Scenery rock | 0.5600 m | Stage | 0.5600 m on GroundObject |
| Hyrule Field breakable boulder | 6.0295 m | GroundObject | 0.6474 m on Object |
| Hyrule Field breakable crate | 4.5846 m | GroundObject | Untested |

The last column is an intervention in a disposable session. Changing the live collision layer alone reversed the result on the chest and liftable rock. The stage body lacked actor data and did not acquire the attachment. Other requirements remain open. A large rise on the boulder also involves an earlier impulse whose cause is unclear.

## Where the extra speed appears

The chest and scenery rock trials had identical inputs, starting facing and initial tilt. Both started at 4.5991 m/s upward on B+3. Both requested 4.2607 m/s on B+4. The rock produced that ordinary speed, while the chest gave 12.9788 m/s. The extra velocity vector on the chest was approximately (−1.738, 8.718, −8.439) m/s, with Y up. Its dot product with the previous unit up axis had magnitude below 0.0001 m/s before rounding.

Two physics constraints linked the player to the chest. A slider guided movement along an axis. A spring-damper kept updating its attachment point during the neutral launch. It stayed engaged through B+15 and switched off on B+16. A directional jump disengaged it at B+4. A stale entry in the constraint list alone does not establish attachment.

Moving both spring attachment points up by 0.585 m once after B+2 suppressed the B+4 boost. A smaller kick followed when the game reset the attachment. Rise fell to 1.1330 m. Moving the slider attachments instead left the rise unchanged. These interventions support the spring explanation. The precise solver formula remains unmeasured.

## Horizontal displacement

On the ranch push box, horizontal speeds at B+4 through B+8 were 8.214, 2.110, 0.974, 0.502 and 0.265 m/s. The center moved just 16.67 cm by B+17. On the nearby floor a separate single-sample spike of 23.88 m/s displaced the center 22.24 cm. Repeating from the new position gave no further drift. Neither demonstrates a sustained slide.

## Route check

A distinct ranch sequence from a push box to the ivy matched the Gym's 400 overlapping position samples on docked Lichii with sloperinaGZ using a 1.0.0 overlay, within 0.501 mm per axis. That comparison checked position only. The layer swaps and the forest and boulder measurements above remain PC experiments.
