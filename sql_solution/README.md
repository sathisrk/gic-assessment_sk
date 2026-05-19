# Batch Job Dependency Resolution

SQL solution to the case study in `SQL_Test_1.xlsx`. Given a set of batch-job steps (`PROG_NAME`) and dependencies (`DEPENDENCY_RULES`),
deduce the order in which the steps should execute and group steps that can run in parallel.

## Approach

The dependencies form a DAG. A step's earliest possible execution level equals the longest path from any root step (`STEP_DEP_ID = 0`) to that
step. A recursive CTE walks the graph from the roots, propagating an integer level forward. Diamond dependencies cause the same step to appear multiple times in the recursion's output; a final `GROUP BY`
with `MAX(level)` collapses to one row per step keeping the longest path.

Steps sharing the same level have no dependency on each other and can run in parallel. The output is ordered by `(level, STEP_SEQ_ID)` for deterministic results.

## Files

    01_schema.sql    Table DDL
    02_data.sql      Sample data from the spreadsheet
    03_solution.sql  The solution query
    04_tests.sql     Five test cases, each printing PASS / FAIL


## Output for the sample data

    UNIT_NBR  level  STEP_SEQ_ID  STEP_PROG_NAME
    1         1      1            PKGIDS_CMMN_UTILITY.PROCIDS_JOB_START
    1         2      2            pkgids_ptf_hrchy_processing.Procids_delete_job_set_nbr
    1         3      3            PKGIDS_PTF_EXTR.ext_static_ptf_table
    1         3      4            PKGIDS_PTF_EXTR.ext_eff_ptf_table
    1         4      5            procids_get_tree_a
    1         4      6            procids_get_tree_b
    1         4      7            procids_get_tree_c
    1         4      8            procids_get_tree_d
    1         4      9            procids_get_tree_e
    1         5      10           procids_get_active_portf
    1         6      11           procids_process_ptf_lineage
    1         7      12           procids_summary_to_bookable_rs
    1         8      13           PKGIDS_CMMN_UTILITY.PROCIDS_JOB_END

