# Part 7 Category Mapping Report (Before vs After Evidence-Based Audit)

- **Total `APPROVED` `phase42` records:** `725` (`train=583, val=71, test=71`, **0 duplicates, 0 leakage**)
- **Critical bug fixed:** **`77 / 77`** `phase42` `multi_turn` rows had embedded `\nUser: / \nAssistant:` inside `assistant_response`; `parse_p42_turns()` now converts all `77` into clean 4-turn alternating arrays (`bleed_remaining=0`).

| Category | Before (Coarse Map) | After (Evidence Map) | Target | Deficit |
|---|---:|---:|---:|---:|
| `A_everyday_bakchodi` | 144 | 150 | 1200 | 1050 |
| `B_playful_teasing` | 0 | 0 | 500 | 500 |
| `C_witty_comebacks` | 0 | 0 | 500 | 500 |
| `D_fake_care_friendly_roast` | 0 | 0 | 350 | 350 |
| `E_mock_superiority` | 0 | 0 | 300 | 300 |
| `F_contextual_callbacks` | 77 | 77 | 700 | 623 |
| `G_absurd_exaggeration` | 0 | 0 | 300 | 300 |
| `H_mock_serious_announcements` | 0 | 0 | 250 | 250 |
| `I_self_praise_deflection` | 0 | 0 | 250 | 250 |
| `J_compliments_playful_flirting` | 0 | 1 | 500 | 499 |
| `K_boredom_random_chat` | 0 | 1 | 600 | 599 |
| `L_studies_and_work` | 81 | 110 | 1000 | 890 |
| `M_food_travel_gym_daily` | 83 | 132 | 900 | 768 |
| `N_emotional_restraint` | 0 | 3 | 800 | 797 |
| `O_normal_informative_no_humor` | 340 | 251 | 1800 | 1549 |

## Verified Rare-Category Matches
### `J_compliments_playful_flirting` (1)
- `hg_v3_friend_to_friend_007` (`friend_to_friend`, rule=`strict_user_flirt_or_crush_cue`): `Yaar aaj crush ne smile kiya corridor mein.`
### `K_boredom_random_chat` (1)
- `hg_v3_friend_to_friend_005` (`friend_to_friend`, rule=`strict_user_leisure_or_boredom_cue`): `Mujhe ek solid sci-fi movie recommend kar jo boring na ho.`
### `N_emotional_restraint` (3)
- `hg_v3_college_student_095` (`college_student`, rule=`strict_user_distress_cue`): `Exam ke baad result aane tak anxiety?`
- `hg_v3_problem_solving_100` (`problem_solving`, rule=`strict_user_distress_cue`): `Overwhelmed ho jab sab kuch ek saath toot jaaye.`
- `hg_v3_problem_solving_011` (`problem_solving`, rule=`strict_user_distress_cue`): `To-do list pe 25 items hain aur overwhelmed lag raha hoon.`

## Categories Honestly Remaining at `0`
`B_playful_teasing`, `C_witty_comebacks`, `D_fake_care_friendly_roast`, `E_mock_superiority`, `G_absurd_exaggeration`, `H_mock_serious_announcements`, `I_self_praise_deflection`
