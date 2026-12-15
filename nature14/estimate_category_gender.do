version 17
clear all
set more off
set processors 1
use "category_gender.dta", clear
keep if eligible_pair == 1
isid doi
assert inrange(year,2016,2020) & !missing(C3, team_n, institution_count, field_id)
assert inlist(mixed_conceptual,0,1) & inlist(mixed_technical,0,1)

gen double y = ln(1 + C3)
gen double log_team = ln(1 + team_n)
gen double log_inst = ln(1 + institution_count)
gen double team_share = team_f / team_n
tempname results
tempfile estimates
postfile `results' int model str22 term long n n_mixed double b se p lo hi r2 using "`estimates'"
local model = 0
foreach sample in "PLOS ONE" "Nature + Science" {
    foreach category in conceptual technical {
        local group = cond("`category'" == "conceptual", "g01", "g02")
        gen byte mixed = mixed_`category'
        gen double log_category_size = ln(1 + n_`group')
        gen byte role_count = r_`group'
        assert mixed == (m_`group' > 0 & f_`group' > 0)
        assert m_`group' + f_`group' > 0
        local terms "mixed"
        foreach spec in baseline adjusted {
            local ++model
            if "`spec'" == "adjusted" {
                local terms "mixed log_team log_inst team_share log_category_size role_count"
            }
            quietly regress y `terms' i.year i.field_id if cohort == "`sample'", vce(robust)
            assert e(sample) == (cohort == "`sample'")
            quietly count if e(sample) & mixed == 1
            local mixed_count = r(N)
            foreach term of local terms {
                quietly lincom `term'
                post `results' (`model') ("`term'") (e(N)) (`mixed_count') ///
                    (r(estimate)) (r(se)) (r(p)) (r(lb)) (r(ub)) (e(r2))
            }
        }
        drop mixed log_category_size role_count
    }
}
postclose `results'
use "`estimates'", clear
assert _N == 28
export delimited using "category_gender_results.csv", replace
display "CATEGORY MODELS COMPLETE"
exit, clear
