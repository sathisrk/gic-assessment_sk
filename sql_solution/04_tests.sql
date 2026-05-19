
-- Tests for solution.sql
-- Test 1: the original case study data (UNIT_NBR = 1)

DELETE FROM DEPENDENCY_RULES;
DELETE FROM PROG_NAME;

INSERT INTO PROG_NAME VALUES
    (1,  1, 'JOB_START'),
    (1,  2, 'DELETE_SET'),
    (1,  3, 'EXTRACT_STATIC'),
    (1,  4, 'EXTRACT_EFF'),
    (1,  5, 'TREE_A'),
    (1,  6, 'TREE_B'),
    (1,  7, 'TREE_C'),
    (1,  8, 'TREE_D'),
    (1,  9, 'TREE_E'),
    (1, 10, 'ACTIVE_PORTF'),
    (1, 11, 'LINEAGE'),
    (1, 12, 'SUMMARY'),
    (1, 13, 'JOB_END');

INSERT INTO DEPENDENCY_RULES VALUES
    (1,  1,  1,  0), (1,  2,  2,  1),
    (1,  3,  3,  2), (1,  4,  4,  2),
    (1,  5,  5,  3), (1,  6,  5,  4),
    (1,  7,  6,  3), (1,  8,  6,  4),
    (1,  9,  7,  3), (1, 10,  7,  4),
    (1, 11,  8,  3), (1, 12,  9,  3),
    (1, 13,  8,  4), (1, 14,  9,  4),
    (1, 15, 10,  5), (1, 16, 10,  6),
    (1, 17, 10,  7), (1, 18, 10,  8),
    (1, 19, 10,  9), (1, 20, 11, 10),
    (1, 21, 12, 11), (1, 22, 13, 12);

WITH RECURSIVE step_paths AS (
    SELECT UNIT_NBR, STEP_SEQ_ID, 1 AS lvl
    FROM DEPENDENCY_RULES WHERE STEP_DEP_ID = 0
    UNION ALL
    SELECT c.UNIT_NBR, c.STEP_SEQ_ID, p.lvl + 1
    FROM DEPENDENCY_RULES c
    INNER JOIN step_paths p
        ON c.UNIT_NBR = p.UNIT_NBR AND c.STEP_DEP_ID = p.STEP_SEQ_ID
),
exec_levels AS (
    SELECT UNIT_NBR, STEP_SEQ_ID, MAX(lvl) AS lvl
    FROM step_paths GROUP BY UNIT_NBR, STEP_SEQ_ID
),
actual AS (
    SELECT p.STEP_SEQ_ID, el.lvl
    FROM PROG_NAME p
    INNER JOIN exec_levels el
        ON p.UNIT_NBR = el.UNIT_NBR AND p.STEP_SEQ_ID = el.STEP_SEQ_ID
),
expected AS (
    SELECT 1 AS STEP_SEQ_ID, 1 AS lvl UNION ALL
    SELECT  2, 2 UNION ALL
    SELECT  3, 3 UNION ALL SELECT  4, 3 UNION ALL
    SELECT  5, 4 UNION ALL SELECT  6, 4 UNION ALL
    SELECT  7, 4 UNION ALL SELECT  8, 4 UNION ALL
    SELECT  9, 4 UNION ALL
    SELECT 10, 5 UNION ALL
    SELECT 11, 6 UNION ALL
    SELECT 12, 7 UNION ALL
    SELECT 13, 8
),
diffs AS (
    -- rows that are in actual but not in expected
    SELECT a.STEP_SEQ_ID, a.lvl
    FROM actual a
    LEFT JOIN expected e
        ON a.STEP_SEQ_ID = e.STEP_SEQ_ID AND a.lvl = e.lvl
    WHERE e.STEP_SEQ_ID IS NULL
    UNION ALL
    -- rows that are in expected but not in actual
    SELECT e.STEP_SEQ_ID, e.lvl
    FROM expected e
    LEFT JOIN actual a
        ON e.STEP_SEQ_ID = a.STEP_SEQ_ID AND e.lvl = a.lvl
    WHERE a.STEP_SEQ_ID IS NULL
)
SELECT
    CASE WHEN (SELECT COUNT(*) FROM diffs) = 0
        THEN 'PASS: Test 1 (full case study UNIT_NBR=1)'
        ELSE 'FAIL: Test 1'
    END AS result;



-- Test 2: a simple linear chain (1 -> 2 -> 3 -> 4)


DELETE FROM DEPENDENCY_RULES;
DELETE FROM PROG_NAME;

INSERT INTO PROG_NAME VALUES
    (2, 1, 'A'), (2, 2, 'B'), (2, 3, 'C'), (2, 4, 'D');

INSERT INTO DEPENDENCY_RULES VALUES
    (2, 1, 1, 0),
    (2, 2, 2, 1),
    (2, 3, 3, 2),
    (2, 4, 4, 3);

WITH RECURSIVE step_paths AS (
    SELECT UNIT_NBR, STEP_SEQ_ID, 1 AS lvl
    FROM DEPENDENCY_RULES WHERE STEP_DEP_ID = 0
    UNION ALL
    SELECT c.UNIT_NBR, c.STEP_SEQ_ID, p.lvl + 1
    FROM DEPENDENCY_RULES c
    INNER JOIN step_paths p
        ON c.UNIT_NBR = p.UNIT_NBR AND c.STEP_DEP_ID = p.STEP_SEQ_ID
),
exec_levels AS (
    SELECT UNIT_NBR, STEP_SEQ_ID, MAX(lvl) AS lvl
    FROM step_paths GROUP BY UNIT_NBR, STEP_SEQ_ID
)
SELECT
    CASE WHEN
        (SELECT lvl FROM exec_levels WHERE STEP_SEQ_ID = 1) = 1
    AND (SELECT lvl FROM exec_levels WHERE STEP_SEQ_ID = 2) = 2
    AND (SELECT lvl FROM exec_levels WHERE STEP_SEQ_ID = 3) = 3
    AND (SELECT lvl FROM exec_levels WHERE STEP_SEQ_ID = 4) = 4
    THEN 'PASS: Test 2 (linear chain 1->2->3->4)'
    ELSE 'FAIL: Test 2' END AS result;



-- Test 3: diamond pattern

DELETE FROM DEPENDENCY_RULES;
DELETE FROM PROG_NAME;

INSERT INTO PROG_NAME VALUES
    (3, 1, 'TOP'), (3, 2, 'LEFT'), (3, 3, 'RIGHT'), (3, 4, 'BOTTOM');

INSERT INTO DEPENDENCY_RULES VALUES
    (3, 1, 1, 0),
    (3, 2, 2, 1),
    (3, 3, 3, 1),
    (3, 4, 4, 2),
    (3, 5, 4, 3);

WITH RECURSIVE step_paths AS (
    SELECT UNIT_NBR, STEP_SEQ_ID, 1 AS lvl
    FROM DEPENDENCY_RULES WHERE STEP_DEP_ID = 0
    UNION ALL
    SELECT c.UNIT_NBR, c.STEP_SEQ_ID, p.lvl + 1
    FROM DEPENDENCY_RULES c
    INNER JOIN step_paths p
        ON c.UNIT_NBR = p.UNIT_NBR AND c.STEP_DEP_ID = p.STEP_SEQ_ID
),
exec_levels AS (
    SELECT UNIT_NBR, STEP_SEQ_ID, MAX(lvl) AS lvl
    FROM step_paths GROUP BY UNIT_NBR, STEP_SEQ_ID
)
SELECT
    CASE WHEN
        (SELECT lvl FROM exec_levels WHERE STEP_SEQ_ID = 1) = 1
    AND (SELECT lvl FROM exec_levels WHERE STEP_SEQ_ID = 2) = 2
    AND (SELECT lvl FROM exec_levels WHERE STEP_SEQ_ID = 3) = 2
    AND (SELECT lvl FROM exec_levels WHERE STEP_SEQ_ID = 4) = 3
    THEN 'PASS: Test 3 (diamond pattern)'
    ELSE 'FAIL: Test 3' END AS result;



-- Test 4: asymmetric merge - one side longer than the other

--   1 -> 2 -> 3 -> 4
--   1 -> 5
--   4 and 5 both feed into 6.

DELETE FROM DEPENDENCY_RULES;
DELETE FROM PROG_NAME;

INSERT INTO PROG_NAME VALUES
    (4, 1, 'A'), (4, 2, 'B'), (4, 3, 'C'),
    (4, 4, 'D'), (4, 5, 'E'), (4, 6, 'F');

INSERT INTO DEPENDENCY_RULES VALUES
    (4, 1, 1, 0),
    (4, 2, 2, 1),
    (4, 3, 3, 2),
    (4, 4, 4, 3),
    (4, 5, 5, 1),
    (4, 6, 6, 4),
    (4, 7, 6, 5);

WITH RECURSIVE step_paths AS (
    SELECT UNIT_NBR, STEP_SEQ_ID, 1 AS lvl
    FROM DEPENDENCY_RULES WHERE STEP_DEP_ID = 0
    UNION ALL
    SELECT c.UNIT_NBR, c.STEP_SEQ_ID, p.lvl + 1
    FROM DEPENDENCY_RULES c
    INNER JOIN step_paths p
        ON c.UNIT_NBR = p.UNIT_NBR AND c.STEP_DEP_ID = p.STEP_SEQ_ID
),
exec_levels AS (
    SELECT UNIT_NBR, STEP_SEQ_ID, MAX(lvl) AS lvl
    FROM step_paths GROUP BY UNIT_NBR, STEP_SEQ_ID
)
SELECT
    CASE WHEN
        (SELECT lvl FROM exec_levels WHERE STEP_SEQ_ID = 4) = 4
    AND (SELECT lvl FROM exec_levels WHERE STEP_SEQ_ID = 5) = 2
    AND (SELECT lvl FROM exec_levels WHERE STEP_SEQ_ID = 6) = 5
    THEN 'PASS: Test 4 (asymmetric merge takes MAX path)'
    ELSE 'FAIL: Test 4' END AS result;



-- Test 5: two independent UNIT_NBRs in the same tables


DELETE FROM DEPENDENCY_RULES;
DELETE FROM PROG_NAME;

INSERT INTO PROG_NAME VALUES
    (10, 1, 'J10_S1'), (10, 2, 'J10_S2'),
    (20, 1, 'J20_S1'), (20, 2, 'J20_S2'), (20, 3, 'J20_S3');

INSERT INTO DEPENDENCY_RULES VALUES
    (10, 1, 1, 0),
    (10, 2, 2, 1),
    (20, 1, 1, 0),
    (20, 2, 2, 1),
    (20, 3, 3, 2);

WITH RECURSIVE step_paths AS (
    SELECT UNIT_NBR, STEP_SEQ_ID, 1 AS lvl
    FROM DEPENDENCY_RULES WHERE STEP_DEP_ID = 0
    UNION ALL
    SELECT c.UNIT_NBR, c.STEP_SEQ_ID, p.lvl + 1
    FROM DEPENDENCY_RULES c
    INNER JOIN step_paths p
        ON c.UNIT_NBR = p.UNIT_NBR AND c.STEP_DEP_ID = p.STEP_SEQ_ID
),
exec_levels AS (
    SELECT UNIT_NBR, STEP_SEQ_ID, MAX(lvl) AS lvl
    FROM step_paths GROUP BY UNIT_NBR, STEP_SEQ_ID
)
SELECT
    CASE WHEN
        (SELECT COUNT(*) FROM exec_levels WHERE UNIT_NBR = 10) = 2
    AND (SELECT COUNT(*) FROM exec_levels WHERE UNIT_NBR = 20) = 3
    AND (SELECT MAX(lvl) FROM exec_levels WHERE UNIT_NBR = 10) = 2
    AND (SELECT MAX(lvl) FROM exec_levels WHERE UNIT_NBR = 20) = 3
    THEN 'PASS: Test 5 (multiple UNIT_NBRs stay isolated)'
    ELSE 'FAIL: Test 5' END AS result;
