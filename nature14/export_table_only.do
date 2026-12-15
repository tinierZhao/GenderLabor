version 17
clear all
set more off
set processors 1
use "grouped_input.dta", clear

keep if inrange(year, 2016, 2020) & !missing(C3)
gen double y = ln(1 + C3)
gen byte cohort = cond(journal_id == 1, 1, 2)
keep if team_n == team_f + team_m & team_f > 0 & team_m > 0
foreach g in g01 g02 {
    keep if n_`g' == f_`g' + m_`g' & f_`g' > 0 & m_`g' > 0 & r_`g' >= 2
    gen byte size_`g' = min(n_`g', 10)
    gen double share_`g' = f_`g' / n_`g'
}
gen double team_share = team_f / team_n
gen double log_team = ln(1 + team_n)
gen double log_inst = ln(1 + institution_count)

local role_controls "i.size_g01 i.size_g02 i.r_g01 i.r_g02"
local team_controls "c.team_share##c.team_share c.log_team c.log_inst"
local group_shares "c.share_g01##c.share_g01 c.share_g02##c.share_g02"
tempname results models
postfile `results' byte cohort model str30 term double estimate se p ///
    using "table_only_terms.dta", replace
postfile `models' byte cohort model long observations double r2 ///
    using "table_only_models.dta", replace

foreach g in 1 2 {
    forvalues m = 1/4 {
        local controls ""
        local terms "w_g01 w_g02"
        if `m' >= 2 local controls "`role_controls'"
        if `m' >= 3 {
            local controls "`controls' `team_controls'"
            local terms "`terms' team_share c.team_share#c.team_share log_team log_inst"
        }
        if `m' == 4 {
            local controls "`controls' `group_shares'"
            local terms "`terms' share_g01 c.share_g01#c.share_g01 share_g02 c.share_g02#c.share_g02"
        }

        quietly regress y w_g01 w_g02 `controls' i.year i.field_id if cohort == `g', vce(robust)
        post `models' (`g') (`m') (e(N)) (e(r2))
        foreach term of local terms {
            quietly lincom `term'
            post `results' (`g') (`m') ("`term'") (r(estimate)) (r(se)) (r(p))
        }
        quietly lincom w_g01 - w_g02
        post `results' (`g') (`m') ("difference") (r(estimate)) (r(se)) (r(p))
    }
}
postclose `results'
postclose `models'
foreach f in table_only_terms table_only_models {
    use "`f'.dta", clear
    export delimited using "`f'.csv", replace
}
display "TABLE ONLY MODELS COMPLETE"
exit, clear
