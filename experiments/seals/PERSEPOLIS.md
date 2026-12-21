# Does seal placement predict the class of a Persepolis tablet?

**Result.** In a test on 693 tablets, a simple lookup using the seal impressions’ positions scored 18.2% versus 19.5% for the number of devices alone. This test did not demonstrate a general predictive gain for exact text class.

## Why test this?

[Hallock's 1969 edition](https://oi.uchicago.edu/sites/default/files/uploads/shared/docs/oip92.pdf#page=88) arranges the texts in categories. Some concern contents and others form. PF numbers therefore cannot be prediction features. [Garrison and Root, Volume I](https://oi.uchicago.edu/sites/default/files/uploads/shared/docs/OIP117P1.pdf) document devices, other impressions and their locations. [Garrison (2017), §2.2.6.2](https://oi.uchicago.edu/sites/default/files/uploads/shared/docs/saoc72.pdf#page=100) discusses sealing protocols for different categories. [Mikołajczak (2018), dissertation abstract](https://hero.epa.gov/reference/6345728/) describes relating seal networks to accounting texts. Demonstrating that placement correlates with some procedures would repeat an established observation. Here we ask how accurately a rule predicts a particular edition category on tablets whose recorded seals are all withheld.

## Initial screen of previously excluded tablets

Our project’s Study 190 linked 949 PF texts to 1,080 Volume I contacts. We omitted the PF documents used for Study 195, required a single usable topic, and used explicit device and surface observations. Additional Volume II and III identifiers come from other-seal mentions in the Volume I register. They have selective coverage. The [derived panel](pf_panel.csv) has 496 links. Within the focal Volume I devices, 31 groups covering 78 documents allowed comparison between different items.

Holding the device constant while changing the item gave 38.3% average agreement on the section label versus 7.0% when shuffling labels among tablets with the same item. Matching also on the number of retained seals and the left-edge pattern raised the expectation to 27.3%. Matching the complete recorded surface pattern raised it to 37.1% (p = .363, 41 of 78 paired documents movable). For the eight groups of companion devices the corresponding values were 50.0% observed versus 6.3%, 36.3% and 43.1% expected. Small and rigid strata limit identification. The same PF document may have more than one seal. Each shuffle reassigns the class of the whole document. Class, subject matter and modern editorial grouping may be related.

These comparisons do not establish that position explains the entire association. Making the pools smaller also means fewer labels can be exchanged. [Source code](persepolis.py) · [Results including exclusions](persepolis.json)

## Fixed prediction test

The [layout plan](layout-plan.md) followed the initial screen and preceded the prediction scores. This is a new internal split, including previously studied objects, with no claim to blind validation. All 949 PF documents were considered. We removed 54 with unresolved additional seal data, 14 with unclear surface fields and five exceptional note entries. Each of the 876 retained documents has an unordered list of device footprints, each a set of the six possible surfaces. The two lists in [layout-panel.csv](layout-panel.csv) are sorted independently. Their positions do not map a particular seal to a particular spot.

For every test tablet, remove it and all records with any of its recorded seal numbers from training, merging letter and star variants for the exclusion. A simple rule predicts the most frequent class among surviving tablets with the exact surface arrangement. If fewer than three such tablets remain, it falls back to the most frequent class at the same device count. The baseline only uses device count and both rules use the same exclusions. Tied labels share credit. Shuffle labels 4,999 times within count and refit both methods. No text, item, seal identity, administrative name, catalogue order or date enters the score.

| Selection | Tablets | Layout | Device count |
|---|---:|---:|---:|
| Primary, omit J, Q and T | 693 | 18.2% | 19.5% |
| Primary, only cases answered by layout | 602 | 16.6% | 18.0% |
| Primary, withhold every connected seal group | 693 | 17.6% | 19.2% |
| All retained | 876 | 23.7% | 24.4% |
| Also omit H, B and C1 from primary | 592 | 25.9% | 24.2% |

The primary permutation p was .5514. The result limits this exact-match method. It leaves open broader classifications, better models and historically specific counter-sealing practices. J, Q and T were removed because of published protocols. The effect of each additional class exclusion is in [layout.json](layout.json). [Evaluation and panel construction](layout.py)

Both included panels contain the coded observations needed to reproduce scores. They derive from Study 190’s project transcription and classification with Study 195 exclusions. Independent transcription from the original monographs and manual validation of IDs remain outstanding. Running the scripts with only an output path uses the included panels. A second argument is for maintainers rebuilding from a local project export containing contacts and texts JSON with fields and rows. The raw export, book pages and editions are not redistributed.
