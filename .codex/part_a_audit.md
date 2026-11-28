# Part A audit log

Scope: candidate entries in Part A only. No PNG, storyboard, explanation, chapter metadata, JPG, manifest, reader, or hook edits in this phase. PDF was opened only if a numeric value or formula appeared suspect; the 04-series proposals retained all given numbers and conditions.

## Resolved entries

| Candidate | Disposition | Notes |
|---|---|---|
| 04-01 Line 40 / 04-01-005 | Already corrected in script | Natural wording retained the active/passive classification. Production/prompt files inspected; neither contains the candidate narration in the corresponding active/passive dialogue. |
| 04-10 Line 21 / 04-10-002 | Corrected | Wording now scopes the Floor rule to this strategy. Existing artwork conveys the same claim without textbook narration. |
| 04-11 Line 27 / 04-11-003 | Corrected | Example values and conditions retained; changed the lead-in to a conversational calculation example. |
| 04-12 Line 31 / 04-12-003 | Corrected | All four example conditions and units retained. |
| 04-12 Line 62 / 04-12-007 | Corrected | Removed source narration; retained the theoretical qualification, Floor condition, maturity, zero probability, and model assumptions. |
| 04-17 Line 60 / 04-17-007 | Corrected | Removed source narration and retained the classification claim. |
| 04-18 Line 44 / 04-18-005 | Corrected | Retained the 50%–150% benchmark constraint as a problem-specific example. |
| 04-19 Line 25 / 04-19-003 | Corrected | Rephrased the concept-diagram description without implying guaranteed results. |
| 04-19 Line 32 / 04-19-004 | Corrected | Removed source narration; retained the stated relation between residual and unsystematic risk. |

Only existing `script.md` files were changed for these candidates. `production.json` and `image_prompts.json` are absent in most of these episodes; where present, the matching candidate narration was not present in the corresponding content, so no new files or unrelated content were created. Exact candidate phrases were searched in storyboard/explanation and other text files; no extra exact matches were found.

## Image-stage handoff

These PNGs visibly retain the candidate source wording or corresponding textbook labels, so review them when the image stage begins: `04-01-005`, `04-11-003`, `04-12-003`, `04-12-007`, `04-17-007`, `04-18-005`, `04-19-003`, `04-19-004`.

`04-10-002` does not need handoff for this candidate: the PNG already expresses the Floor condition without source narration. No 390px review was performed, as requested.

## Read-only prior replacement check

Read-only hash comparison against the OS temp pre-rebuild archive passed for all nine PNGs: `07-08-001..008` and `07-10-003` match their backups. No restoration was needed in this turn.

| 06-04 Line 32 / 06-04-005 | Corrected | Script, production dialogue, and matching prompt dialogue synchronized; risk warning retained. |
| 06-04 Line 38 / 06-04-006 | Corrected | Source narration removed; “off-balance transaction” concept retained. |
| 06-04 Line 43 / 06-04-007 | Corrected | Rephrased futures/spot price distinction without changing F>S/F<S definitions. |

All three edited JSON files parsed successfully after edits. No exact candidate sentences were found in other text files outside the scoped script/production/prompt files.

Image-stage handoff additions: `06-04-005`, `06-04-006`, `06-04-007`; current PNGs visibly retain source/page wording corresponding to the revised script. No artwork was changed and no 390px preview was made.

Progress after completed episode 06-04: 12/39 unique candidates (30.8%).
| 06-19 Line 33 / 06-19-003 | Corrected | Script, production dialogue, and prompt dialogue synchronized. Moved/reused the exact interval calculation in production visual labels; the label already held the calculation and remains unchanged. The dialogue now explains the interval average and distinguishes it from a point derivative. Mental check: (13−10)/(110−100)=3/10=0.3. |

The PNG remains untouched and is on the image-stage handoff list because its displayed dialogue still uses the previous wording and its number slips say “교재 예제.” No PDF was needed because the arithmetic is straightforward and unchanged. No 390px review was done.

Progress after completed episode 06-19: 13/39 unique candidates (33.3%).
| 08-04 Line 51 / 08-04-004 | Corrected | Replaced source narration while preserving the next sentence distinguishing anticipated and unanticipated policy changes. PNG already expresses the concept without the candidate narration; no handoff. |
| 08-05 Line 55 / 08-05-005 | Corrected | Rephrased the empirical finding without changing the 1:1 comparison. PNG still attributes the result to the textbook; handoff added. |
| 08-10 Line 51 / 08-10-005 | Corrected | Preserved the meaning that BSI 140 is not 140% growth and retained the 70/30 example. Arithmetic is consistent with the surrounding formula. PNG's labels and formula already present the scenario; no handoff. |

These episodes have no `production.json` or `image_prompts.json`; no new files were created. No exact candidate sentences were found in other text files outside `script.md`. No PDF or 390px review was needed/performed.

Image-stage handoff addition: `08-05-005`.

Progress after completed 08-10 episode: 16/39 unique candidates (41.0%).


## Candidate dispositions (all 39 unique candidates)

All 39 unique entries reviewed by matching their current sentences and surrounding dialogue. Every candidate was corrected in the scoped script; none required a pending disposition. `09-03 Line 29` is one unique candidate represented by two checked rows. No exact old candidate sentence was found in out-of-scope text files. All corresponding candidate script replacement phrases are present.

| Candidate | Result | Note |
|---|---|---|

Candidate equations removed from dialogue were retained in the matching `production.json` `labels` arrays. Existing source metadata was copied from chapter metadata and retained; no `sourcePage`/`sourceDetails` fields were removed. No candidate `image_prompts.json` existed in the 09-series episodes, so none was created. JSON syntax check passed for all 92 production/prompt JSON files in the project.

### 09-series equation-label record

Exact equations are preserved in production visual labels for `09-02-007`, `09-03-003`, `09-03-005`, `09-04-004`, `09-04-005`, `09-05-003`, `09-06-002`, `09-06-005`, `09-06-006`, `09-07-004`, `09-07-005`, `09-07-006`, `09-07-008`, and `09-08-009`. `09-04-005` also retains `?M=14%` as a visual label.

### Read-only image confirmation and art-stage handoff

All inspected PNGs remain unchanged. Add these 09-series cuts to the later art lettering/label alignment queue: `09-03-005`, `09-04-002`, `09-04-005`, `09-05-007`, `09-06-008`, `09-07-006`, `09-07-007`, `09-07-008`. Their displayed ???/?? ??? badge/dialogue conflicts with the corrected reader-facing script wording. `09-08-004` already presents the concepts without source narration; `09-08-009` already presents the formula and explanation without source narration, so neither needs handoff for this candidate. Other inspected 09 target PNGs did not show the removed source narration. No PNGs were edited, no 390px review was done, and no export/reader/manifest/hook work was performed.

### Episode completion progress (unique candidates / 39)

04-series: 9/39 (23.1%); 06-04: 12/39 (30.8%); 06-19: 13/39 (33.3%); 08-10: 16/39 (41.0%).

09-01: 19/39 (48.7%); 09-02: 21/39 (53.8%); 09-03: 23/39 (59.0%); 09-04: 26/39 (66.7%); 09-05: 28/39 (71.8%); 09-06: 32/39 (82.1%); 09-07: 37/39 (94.9%); 09-08: 39/39 (100%).

Final candidate document state: 39 unique candidates resolved, 40 PART A list rows checked, all dispositions recorded; all JSON parsed successfully.

## PART A image alignment — current pass

| Cut | Decision | Changes / verification |
|---|---|---|
| 04-01-005 | Corrected | Removed “교재에서는” from the teacher balloon and matched the approved line. Kept comparison chart and disclaimer. Original 1024×1536 and 390px preview checked. |
| 04-11-003 | Corrected | Replaced the textbook-number banner and note with a calculation-example label/disclaimer. Preserved inputs 100/90/90/4 and 100−4=96. Original and 390px preview checked. This episode has no production.json or image_prompts.json. |
| 04-12-003 | Corrected | Removed source wording from the example heading/formula label/disclaimer. Preserved 100억, 85억, 연 4%, 1년 and 85/(1+0.04)=81.73억. Original and 390px preview checked. |
| 04-12-007 | Corrected | Removed textbook-source language from dialogue, evidence card and chart heading; retained the theoretical assumptions, Floor condition and no-guarantee warning. Original and 390px preview checked. |

Image-stage progress: 4/21 cuts (19.0%). Remaining handoff cuts are not yet adjudicated. No official JPG export, manifest/reader update, or final hook was run.
| 04-17-007 | Corrected | Replaced teacher balloon with the approved classification wording. PER/PBR and reversal-group board preserved. Original 1024×1536 and 390px preview checked. |

Image-stage progress: 5/21 cuts (23.8%).
| 04-18-005 | Corrected | Removed source framing from the example heading and teacher balloon; preserved the current script dialogue, 20% benchmark example, 50%–150% bounds and resulting 10%–30% range. Original 1024×1536 and 390px preview checked. |

Image-stage progress: 6/21 cuts (28.6%).
| 04-19-003 | Corrected | Removed the textbook book/line and aligned both dialogue lines and speaker tails to the current script; preserved the passive/active return-distribution chart. Original and 390px preview checked. |
| 04-19-004 | Corrected | Removed source narration and book prop; aligned the tracking-error definition and residual/unsystematic-risk explanation to the script in correct reading order and speaker attribution. Original and 390px preview checked. |

Image-stage progress: 8/21 cuts (38.1%).
| 06-04-005 | Corrected | Updated visible example wording and exact teacher dialogue; preserved 1억원, 15%, 1,500만원 and the product-specification disclaimer. Synchronized this cut's existing production labels/scene and image prompt. Source chapter/page/details preserved. Both JSON files parsed. Original 1024×1536 and 390px preview checked. |

Image-stage progress: 9/21 cuts (42.9%).
| 06-04-006 | Corrected | Removed “교재 p.318” narration, aligned the teacher balloon to the script, and kept the note-disclosure and off-balance term. Updated only this cut's production scene/labels and prompt; source fields preserved. Both JSON files parsed. Original and 390px preview checked. |

Image-stage progress: 10/21 cuts (47.6%).
| 06-04-007 | Corrected | Removed page/book narration; synchronized the teacher line and comparison labels F>S / F<S. Updated only this cut's production scene/labels and prompt; source fields preserved. Both JSON files parsed. Original 1024×1536 and 390px preview checked. |

Image-stage progress: 11/21 cuts (52.4%).
| 06-19-003 | Corrected | Replaced both source labels with “예시 조건”; synchronized the full script line and interval formula. Updated only this cut's production title/labels and prompt; source fields preserved. Both JSON files parsed. Original 1024×1536 and 390px preview checked. |

Image-stage progress: 12/21 cuts (57.1%).
| 08-05-005 | Corrected | Replaced the teacher's source narration with the current script line, preserved 5%=3%+2% and moved the 0.6~0.8 research value to a non-spoken visual note. No production/prompt JSON exists for this episode. Original-size and 390px review passed. |

Image-stage progress: 13/21 cuts (61.9%).
| 09-03-005 | Corrected | Removed textbook-example source language from balloons/board while preserving C=7, Rf=5%, E(Ra)=16%, σa=15%, the exact weight equation and 69.8%/30.2% allocation. Existing production dialogue/formula labels already matched; no image_prompts.json exists. Original and 390px preview checked. |

Image-stage progress: 14/21 cuts (66.7%).
| 09-04-002 | Corrected | Removed the source wording from the teacher balloon and matched the current script's model assumptions/example explanation. Risk-free asset at σ=0 and real-product caveat preserved. Existing production dialogue already matched; no prompt JSON. Original and 390px preview checked. |
| 09-04-005 | Corrected | Removed “교재 예제” labels and the girl's source-reading balloon; synchronized the teacher and learner lines to script. Preserved RVAR formula, 18%/8%/14% inputs, 0.7143 result and meaning. Existing production labels/dialogue already matched; no prompt JSON. Original and 390px preview checked. |

Image-stage progress: 16/21 cuts (76.2%).
| 09-05-007 | Corrected | Replaced the “원전 계산 예” balloon with a reader-facing calculation result. Preserved correlation 0.5, stock σ=0.8, market σ=0.5, market variance 0.25, formula and β=0.8. Production dialogue/labels already matched; no prompt JSON. Original and 390px preview checked. |

Image-stage progress: 17/21 cuts (81.0%).
| 09-06-008 | Recreated | Original cut showed portfolio weights and βp=1.32, which conflict with the current script's individual-beta example. Regenerated from script/storyboard context and canonical character reference. Preserved the intended data: σm=0.1, σm²=0.01; J inputs 0.5/0.2 → βj=1; K inputs 0.6/0.3 → βk=1.8. Synchronized this cut's production dialogue/labels; source metadata preserved and JSON parsed. Original and 390px preview checked. No image_prompts.json exists. |

Image-stage progress: 18/21 cuts (85.7%).
| 09-07-006 | Recreated | Current script/storyboard specifies matched A-buy/B-short positions of KRW 1 billion each, factor cancellation, and KRW 30 million theoretical gain. Final art shows those values and only the two scripted dialogue lines. Production dialogue/labels synchronized; source metadata preserved and JSON parsed. Original 1024x1536 and 390px preview checked. No image prompt exists. |
| 09-07-007 | Recreated | Existing speech included lines absent from the script and a transition into the next cut. Rebuilt with the two scripted speakers/lines, while preserving A/B inputs, Rf=3%, and the 0.1167 vs 0.15 excess-return/beta calculations. Production dialogue/labels synchronized; source metadata preserved and JSON parsed. Original and 390px preview checked. No image prompt exists. |
| 09-07-008 | Recreated | Existing art assigned scripted lines to different speakers and added an extra spoken line. Rebuilt with the sister and male friend speaking the two current script lines; preserved C weights, beta 0.6, expected return 10%, and 2%p comparison. Production dialogue/labels synchronized; source metadata preserved and JSON parsed. Original and 390px preview checked. No image prompt exists. |

Image-stage progress: 21/21 cuts (100%). All requested image and cut-JSON alignment work is complete. Official JPG export, upload manifest/reader updates, and final hook remain explicitly deferred as instructed.
