version 17
clear all
set more off
set processors 1
use "grouped_input.dta", clear

keep if inrange(year, 2016, 2020) & !missing(C3)
gen double y = ln(1 + C3)
gen byte cohort = cond(journal_id == 1, 1, 2)

* Complete contributor labels in both groups and at least two recorded
* component roles per group. Each paper contributes one observation.
keep if team_n == team_f + team_m & team_f > 0 & team_m > 0
foreach g in g01 g02 {
    keep if n_`g' == f_`g' + m_`g' & f_`g' > 0 & m_`g' > 0 & r_`g' >= 2
    gen byte size_`g' = min(n_`g', 10)
    gen double share_`g' = f_`g' / n_`g'
}
gen double team_share = team_f / team_n
gen double log_team = ln(team_n)
gen double log_inst = ln(1 + institution_count)
egen field_year = group(year field_id)
gen byte arrangement = 2 * w_g01 + w_g02
local team "c.team_share##c.team_share c.log_team c.log_inst"
* The two category-specific active-role counts sum to total role breadth.
local roles "i.size_g01 i.size_g02 i.r_g01 i.r_g02"
local basic "i.year i.field_id i.journal_id"
local shares "c.share_g01##c.share_g01 c.share_g02##c.share_g02"

tempname terms models support
postfile `terms' byte cohort str16 spec str30 term double estimate se p ci_low ci_high ///
    using "word_terms.dta", replace
postfile `models' byte cohort str16 spec long n double r2 ///
    byte controls field_year category_shares using "word_models.dta", replace
postfile `support' byte cohort str16 spec long n0 n1 n2 n3 ///
    using "word_support.dta", replace

foreach g in 1 2 {
    foreach spec in baseline main field_year common category_shares {
        local x ""
        local sample "cohort == `g'"
        local adjusted = "`spec'" != "baseline"
        if `adjusted' local x "`roles' `team'"
        if "`spec'" == "common" local sample "`sample' & inrange(year,2018,2020)"
        if "`spec'" == "category_shares" local x "`x' `shares'"
        if "`spec'" == "field_year" {
            quietly areg y w_g01 w_g02 `x' i.journal_id if `sample', absorb(field_year) vce(robust)
        }
        else {
            quietly regress y w_g01 w_g02 `x' `basic' if `sample', vce(robust)
        }
        post `models' (`g') ("`spec'") (e(N)) (e(r2)) (`adjusted') ///
            ("`spec'" == "field_year") ("`spec'" == "category_shares")
        forvalues c = 0/3 {
            quietly count if e(sample) & arrangement == `c'
            local n`c' = r(N)
        }
        assert `n0' + `n1' + `n2' + `n3' == e(N)
        post `support' (`g') ("`spec'") (`n0') (`n1') (`n2') (`n3')

        local requested "w_g01 w_g02"
        if `adjusted' local requested "`requested' team_share c.team_share#c.team_share log_team log_inst"
        foreach term of local requested {
            quietly lincom `term'
            post `terms' (`g') ("`spec'") ("`term'") (r(estimate)) (r(se)) (r(p)) (r(lb)) (r(ub))
        }
        quietly lincom w_g01 - w_g02
        post `terms' (`g') ("`spec'") ("difference") (r(estimate)) (r(se)) (r(p)) (r(lb)) (r(ub))
    }
}
postclose `terms'
postclose `models'
postclose `support'
foreach file in word_terms word_models word_support {
    use "`file'.dta", clear
    export delimited using "`file'.csv", replace
}
display "MANUSCRIPT MODELS COMPLETE"
exit, clear
