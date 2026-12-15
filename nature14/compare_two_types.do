version 17
clear all
set more off
set processors 1
use "grouped_input.dta", clear

gen byte cohort = cond(journal_id == 1, 1, 2)
gen double y_cit3 = ln(1 + C3) if year <= 2020
gen double y_disruption = 1000 * disruption if year <= 2021 & network_valid == 1
gen double y_hit10 = 100 * hit10 if year <= 2021

* The same papers are eligible for both contrasts. Each paper appears once.
keep if team_n == team_f + team_m & team_f > 0 & team_m > 0
foreach g in g01 g02 {
    keep if n_`g' == f_`g' + m_`g' & f_`g' > 0 & m_`g' > 0 & r_`g' >= 2
    gen byte size_`g' = min(n_`g', 10)
}
gen double team_share = team_f / team_n
gen double log_team = ln(team_n)
gen double log_inst = ln(1 + institution_count)
gen byte arrangement = 2 * w_g01 + w_g02
local controls "i.size_g01 i.size_g02 i.r_g01 i.r_g02 c.team_share##c.team_share c.log_team c.log_inst c.roles_n i.year i.field_id i.journal_id"

tempname results support
postfile `results' byte cohort str10 outcome str15 term long n ///
    double estimate se ci_low ci_high p using "joint_results.dta", replace
postfile `support' byte cohort str10 outcome long neither only_technical only_conceptual both ///
    using "joint_support.dta", replace
foreach outcome in cit3 disruption hit10 {
    foreach g in 1 2 {
        quietly regress y_`outcome' w_g01 w_g02 `controls' if cohort == `g', vce(robust)
        foreach term in conceptual technical difference {
            if "`term'" == "conceptual" quietly lincom w_g01
            if "`term'" == "technical" quietly lincom w_g02
            if "`term'" == "difference" quietly lincom w_g01 - w_g02
            post `results' (`g') ("`outcome'") ("`term'") (e(N)) ///
                (r(estimate)) (r(se)) (r(lb)) (r(ub)) (r(p))
        }
        forvalues cell = 0/3 {
            quietly count if e(sample) & arrangement == `cell'
            local n`cell' = r(N)
        }
        assert `n0' + `n1' + `n2' + `n3' == e(N)
        post `support' (`g') ("`outcome'") (`n0') (`n1') (`n2') (`n3')
    }
}
postclose `results'
postclose `support'
use "joint_results.dta", clear
export delimited using "joint_results.csv", replace
use "joint_support.dta", clear
export delimited using "joint_support.csv", replace
display "JOINT COMPARISON COMPLETE"
exit, clear
