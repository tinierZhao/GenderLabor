# Role-Specific Gender Diversity and Citation Impact in Scientific Collaboration

## Overview

This repository contains the data and source code for the paper **"Role-Specific Gender Diversity and Citation Impact in Scientific Collaboration."**

Research on gender diversity in scientific collaboration has largely focused on overall team composition. Less attention has been paid to how women and men divide and share research responsibilities within scientific teams.

Drawing on author contribution statements from *PLOS ONE*, *Nature*, and *Science*, this study examines gender representation across 14 contribution roles and the association between shared role participation and three-year citation impact.

Specifically, we address two research questions.

- **RQ1.** How are women and men represented across scientific contribution roles?
- **RQ2.** How is role sharing between women and men associated with citation impact across role categories?

Our main findings are summarized below.

- Gender representation varies considerably across research roles. Women account for relatively larger shares of contributors in Investigation, Data curation, and Validation, while men are more strongly represented in Software, Supervision, and Conceptualization.
- Shared participation by women and men in **Conceptual design and presentation** is positively associated with three-year citation impact.
- No statistically significant association is observed for **Technical execution and support** after adjustment.
- These patterns are consistent across *PLOS ONE* and the combined *Nature* and *Science* sample.

## Research Framework

The research framework consists of three main stages, covering data collection, data processing and integration, and empirical analysis.

We extracted author contribution statements, matched authors to their research responsibilities, and inferred author gender. We then integrated article-level citation data to examine gender representation and shared participation across contribution roles.


## Dataset

### Data collection

We collected research articles containing author contribution statements from *PLOS ONE*, *Nature*, and *Science*. After contribution processing and gender inference, the descriptive dataset comprised **124,979 articles** and **909,738 authorship records**.

**Table 1. Descriptive statistics of the dataset**

| Journal | Publication period | Papers | Male authorships | Female authorships | Total authorships |
|:---|:---:|---:|---:|---:|---:|
| PLOS ONE | 2016–2024 | 110,842 | 435,517 | 284,673 | 720,190 |
| Nature | 2006–2024 | 12,484 | 118,768 | 45,505 | 164,273 |
| Science | 2018–2024 | 1,653 | 17,908 | 7,367 | 25,275 |
| **Total** | — | **124,979** | **572,193** | **337,545** | **909,738** |

Each authorship record corresponds to one author on one article.

### Author contribution identification

Author contribution statements vary across journals in their structure and level of detail. We harmonized these statements using the Contributor Roles Taxonomy (CRediT).

- **PLOS ONE** — We extracted structured contribution records and matched author initials to names in the byline where necessary.
- **Nature and Science** — We processed free-text contribution statements, identified author–task relationships, and mapped the extracted research activities to CRediT roles using GPT-4o.


We evaluated the classification results against manually annotated task descriptions.

| Task descriptions | Sample size | Agreement with manual coding |
|:---|---:|---:|
| High-frequency descriptions | 1,000 | 97.3% |
| Low-frequency descriptions | 500 | 91.8% |

### Gender identification

We used [Genderize.io](https://genderize.io/) to infer author gender from names. The predictions achieved 91.4% agreement with reference labels in a benchmark dataset containing 11,932 authors from the ACL Anthology.

### Citation data

We matched articles to SciSciNet v2 using their Digital Object Identifiers (DOIs) and obtained three-year citation counts.

To allow for a complete three-year citation window, the citation analysis covered articles published between 2016 and 2020, with the *Science* sample covering 2018–2020.

## Methodology

### Classification of contribution roles

We grouped the 14 CRediT roles into two functional categories according to the nature of the research activities.

| Conceptual design and presentation | Technical execution and support |
|:---|:---|
| Conceptualization | Investigation |
| Methodology | Formal analysis |
| Supervision | Data curation |
| Project administration | Software |
| Writing – original draft | Validation |
| Writing – review & editing | Funding acquisition |
| Visualization | Resources |

### Shared role participation

We measured shared role participation separately for each functional category.

Eligible articles included at least two distinct contribution roles within the category, contributions from both women and men, and complete gender information.

The shared role indicator was defined as follows.

| Value | Definition |
|:---:|:---|
| **1** | Women and men share at least one specific CRediT role within the category. |
| **0** | Women and men contribute exclusively to separate CRediT roles within the category. |

This measure distinguishes gender representation within a broad category of research activities from shared participation in specific research roles.

### Regression specification

We estimated ordinary least squares (OLS) regression models separately for each functional category in *PLOS ONE* and the combined *Nature* and *Science* sample.

Three-year citation impact was measured as

$$
Y_i = \ln(1+C_{i,3})
$$

where $C_{i,3}$ denotes the number of citations received by article $i$ within three years of publication.

The adjusted regression model was specified as

$$
Y_i = \alpha + \beta SharedRole_{ic}
+ \mathbf{X}_{ic}^{\prime}\gamma
+ \lambda_t + \delta_f + \varepsilon_i
$$

where $\mathbf{X}_{ic}$ represents the control variables, and $\lambda_t$ and $\delta_f$ denote publication-year and field fixed effects, respectively.

**Table 2. Definitions of regression variables**

| Variable | Definition |
|:---|:---|
| Three-year citations | Number of citations received within three years of publication. |
| Shared role | Whether women and men share at least one specific contribution role within the category. |
| Team size | Total number of authors. |
| Institutional count | Number of institutions associated with the article. |
| Share of women | Proportion of women among team members. |
| Category contributors | Number of distinct authors contributing to the category. |
| Recorded category roles | Number of distinct contribution roles recorded within the category. |
| Publication year | Publication-year fixed effects. |
| Field | Top-level research field fixed effects. |

## Results

### 1. Gender representation across contribution roles

Gender representation varied considerably across the 14 CRediT roles. Women accounted for relatively larger shares of contributors in experimental and data-related activities. Men were more strongly represented in several leadership, conceptual, and technical roles.

#### PLOS ONE

In *PLOS ONE*, women's mean share of contributors was highest in Investigation (42.9%), followed by Writing – original draft (41.9%) and Data curation (41.6%). The lowest shares were observed in Software (30.6%) and Supervision (31.6%).

<p align="center">
  <img src="assets/figures/fig3_plos_one.png" width="950" alt="Gender representation across contribution roles in PLOS ONE">
</p>

<p align="center">
  <strong>Figure 3.</strong> Gender representation across contribution roles in <em>PLOS ONE</em>
</p>

#### Nature and Science

A similar pattern emerged in *Nature* and *Science*. Women's mean share was highest in Validation (33.3%), Investigation (30.9%), and Data curation (28.8%). Software (15.6%) and Supervision (18.7%) recorded the lowest shares.

<p align="center">
  <img src="figures/fig4_nature_science.png" width="950" alt="Gender representation across contribution roles in Nature and Science">
</p>

<p align="center">
  <strong>Figure 4.</strong> Gender representation across contribution roles in <em>Nature</em> and <em>Science</em>
</p>

### 2. Shared role participation and citation impact

We examined whether shared participation by women and men in specific research roles was associated with three-year citation impact.

The following table summarizes the main regression results across the two functional categories and journal samples.

| Journal sample | Functional category | Observations | Baseline model | Adjusted model |
|:---|:---|---:|---:|---:|
| PLOS ONE | Conceptual design and presentation | 52,512 | 0.1341\*\*\* | **0.0549\*\*** |
| PLOS ONE | Technical execution and support | 50,345 | 0.0806\*\*\* | 0.0225 |
| Nature and Science | Conceptual design and presentation | 1,739 | 0.5357\*\*\* | **0.3447\*\*\*** |
| Nature and Science | Technical execution and support | 2,898 | 0.1536 | −0.0925 |

*Note.* The table reports regression coefficients for shared role participation. All models include publication-year and field fixed effects. \* p < 0.10, \*\* p < 0.05, \*\*\* p < 0.01.

#### Conceptual design and presentation

Articles in which women and men shared at least one role in conceptual design and presentation had significantly higher three-year citation impact than those in which they contributed exclusively to separate roles.

The positive association remained statistically significant after adjustment in both *PLOS ONE* (β = 0.0549, p < 0.05) and *Nature* and *Science* (β = 0.3447, p < 0.01).

#### Technical execution and support

For technical execution and support, the positive association observed in the baseline model for *PLOS ONE* weakened after adjustment. No statistically significant association was observed in either journal sample.

These findings highlight the importance of the internal division of labor in understanding the relationship between gender diversity and scientific impact.

### 3. Detailed regression results

<details>
<summary><strong>Table 3. Shared conceptual design and presentation roles and three-year citations in PLOS ONE</strong></summary>

| Variables | Model (1) | Model (2) |
|:---|---:|---:|
| Shared role | 0.1341\*\*\*<br>(0.0231) | 0.0549\*\*<br>(0.0238) |
| ln(1 + Team size) | — | 0.0789\*\*\*<br>(0.0183) |
| ln(1 + Institutional count) | — | 0.1065\*\*\*<br>(0.0095) |
| Share of women | — | 0.0614\*\*\*<br>(0.0194) |
| ln(1 + Category contributors) | — | 0.1008\*\*\*<br>(0.0189) |
| Recorded category roles | — | −0.0021<br>(0.0033) |
| Publication-year FE | Yes | Yes |
| Field FE | Yes | Yes |
| Observations | 52,512 | 52,512 |
| R² | 0.014 | 0.029 |

</details>

<details>
<summary><strong>Table 4. Shared technical execution and support roles and three-year citations in PLOS ONE</strong></summary>

| Variables | Model (3) | Model (4) |
|:---|---:|---:|
| Shared role | 0.0806\*\*\*<br>(0.0161) | 0.0225<br>(0.0168) |
| ln(1 + Team size) | — | 0.1973\*\*\*<br>(0.0224) |
| ln(1 + Institutional count) | — | 0.1165\*\*\*<br>(0.0096) |
| Share of women | — | 0.0742\*\*\*<br>(0.0200) |
| ln(1 + Category contributors) | — | −0.0387\*<br>(0.0219) |
| Recorded category roles | — | 0.0014<br>(0.0027) |
| Publication-year FE | Yes | Yes |
| Field FE | Yes | Yes |
| Observations | 50,345 | 50,345 |
| R² | 0.015 | 0.030 |

</details>

<details>
<summary><strong>Table 5. Shared conceptual design and presentation roles and three-year citations in Nature and Science</strong></summary>

| Variables | Model (5) | Model (6) |
|:---|---:|---:|
| Shared role | 0.5357\*\*\*<br>(0.1233) | 0.3447\*\*\*<br>(0.1126) |
| ln(1 + Team size) | — | 0.4232\*\*\*<br>(0.0533) |
| ln(1 + Institutional count) | — | −0.2679\*\*\*<br>(0.0437) |
| Share of women | — | −0.2034<br>(0.1354) |
| ln(1 + Category contributors) | — | 0.1709\*\*\*<br>(0.0614) |
| Recorded category roles | — | −0.0025<br>(0.0193) |
| Publication-year FE | Yes | Yes |
| Field FE | Yes | Yes |
| Observations | 1,739 | 1,739 |
| R² | 0.077 | 0.171 |

</details>

<details>
<summary><strong>Table 6. Shared technical execution and support roles and three-year citations in Nature and Science</strong></summary>

| Variables | Model (7) | Model (8) |
|:---|---:|---:|
| Shared role | 0.1536<br>(0.1151) | −0.0925<br>(0.1132) |
| ln(1 + Team size) | — | 0.4899\*\*\*<br>(0.0649) |
| ln(1 + Institutional count) | — | −0.1816\*\*\*<br>(0.0325) |
| Share of women | — | −0.2516\*\*<br>(0.1058) |
| ln(1 + Category contributors) | — | −0.0123<br>(0.0639) |
| Recorded category roles | — | 0.0143<br>(0.0183) |
| Publication-year FE | Yes | Yes |
| Field FE | Yes | Yes |
| Observations | 2,898 | 2,898 |
| R² | 0.077 | 0.151 |

</details>

*Note.* The dependent variable is the natural logarithm of one plus the three-year citation count. Robust standard errors are reported in parentheses. \* p < 0.10, \*\* p < 0.05, \*\*\* p < 0.01.

## Resources

The following resources were used for contribution classification, gender identification, and bibliometric data integration.

- [CRediT](https://credit.niso.org/) — Contributor Roles Taxonomy
- [Genderize.io](https://genderize.io/) — Author gender inference
- [OpenAlex](https://openalex.org/) — Bibliographic metadata and research field classification
- [SciSciNet](https://github.com/ScienceOfScience/SciSciNet) — Scientific publication and citation data

## Citation

If you use the data or code from this repository in your research, please cite the following paper.

Hongye Zhao, Jiaqi Zeng, Yi Zhao, Jingyuan Li, and Chengzhi Zhang. *Role-Specific Gender Diversity and Citation Impact in Scientific Collaboration*.

```bibtex
@unpublished{zhao_role_specific_gender_diversity,
  title  = {Role-Specific Gender Diversity and Citation Impact in Scientific Collaboration},
  author = {Zhao, Hongye and Zeng, Jiaqi and Zhao, Yi and Li, Jingyuan and Zhang, Chengzhi},
  note   = {Research manuscript}
}
```
