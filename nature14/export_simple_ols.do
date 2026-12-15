version 17
clear all
set more off
set processors 1
use "grouped_input.dta", clear

keep if inrange(year, 2016, 2020) & !missing(C3)
keep if team_n == team_f + team_m & team_f > 0 & team_m > 0
gen double y = ln(1 + C3)
gen byte cohort = cond(journal_id == 1, 1, 2)
gen double log_team = ln(1 + team_n)
gen double log_inst = ln(1 + institution_count)
gen double team_share = team_f / team_n

tempname estimates models
postfile `estimates' byte cohort str3 category str10 spec str18 term double estimate se p ci_low ci_high ///
    using "simple_ols_terms.dta", replace
postfile `models' byte cohort str3 category str10 spec long observations n_one n_zero double r2 ///
    using "simple_ols_models.dta", replace

foreach category in g01 g02 {
    * The reference group contains men and women in distinct component roles.
    gen byte eligible = n_`category' == f_`category' + m_`category' & ///
        f_`category' > 0 & m_`category' > 0 & r_`category' >= 2
    gen double log_category_size = ln(1 + n_`category')
    gen byte role_count = r_`category'
    gen byte same_role = w_`category'
    foreach g in 1 2 {
        foreach spec in unadjusted adjusted fe_only {
            local rhs ""
            local terms "same_role"
            local restriction "eligible"
            if "`spec'" == "adjusted" {
                local rhs "log_team log_inst team_share log_category_size role_count i.year i.field_id"
                local terms "`terms' log_team log_inst team_share log_category_size role_count"
            }
            if "`spec'" == "fe_only" {
                local rhs "i.year i.field_id"
                local restriction "adjusted_sample"
            }
            quietly regress y same_role `rhs' if cohort == `g' & `restriction', vce(robust)
            if "`spec'" == "adjusted" {
                quietly gen byte adjusted_sample = e(sample)
            }
            quietly count if e(sample) & same_role == 1
            local yes = r(N)
            post `models' (`g') ("`category'") ("`spec'") (e(N)) (`yes') (e(N) - `yes') (e(r2))
            foreach term of local terms {
                quietly lincom `term'
                post `estimates' (`g') ("`category'") ("`spec'") ("`term'") ///
                    (r(estimate)) (r(se)) (r(p)) (r(lb)) (r(ub))
            }
        }
        drop adjusted_sample
    }
    drop eligible log_category_size role_count same_role
}
postclose `estimates'
postclose `models'
foreach file in simple_ols_terms simple_ols_models {
    use "`file'.dta", clear
    export delimited using "`file'.csv", replace
}
display "SIMPLE OLS COMPLETE"
exit, clear
