
-- Solution: deduce the execution order for batch job steps.

WITH RECURSIVE step_paths (UNIT_NBR, STEP_SEQ_ID, execution_level) AS (
    -- Anchor: starting steps
    SELECT
        UNIT_NBR,
        STEP_SEQ_ID,
        1 AS execution_level
    FROM DEPENDENCY_RULES
    WHERE STEP_DEP_ID = 0

    UNION ALL

    -- Recursive case: walk one edge at a time, pushing the level down
    SELECT
        child.UNIT_NBR,
        child.STEP_SEQ_ID,
        parent.execution_level + 1
    FROM DEPENDENCY_RULES AS child
    INNER JOIN step_paths AS parent
        ON child.UNIT_NBR    = parent.UNIT_NBR
       AND child.STEP_DEP_ID = parent.STEP_SEQ_ID
),
exec_levels AS (
    -- Collapse to one row per step, keeping the longest path.
    SELECT
        UNIT_NBR,
        STEP_SEQ_ID,
        MAX(execution_level) AS execution_level
    FROM step_paths
    GROUP BY UNIT_NBR, STEP_SEQ_ID
)
SELECT
    p.UNIT_NBR,
    el.execution_level,
    p.STEP_SEQ_ID,
    p.STEP_PROG_NAME
FROM PROG_NAME AS p
INNER JOIN exec_levels AS el
    ON  p.UNIT_NBR    = el.UNIT_NBR
    AND p.STEP_SEQ_ID = el.STEP_SEQ_ID
ORDER BY
    p.UNIT_NBR,
    el.execution_level,
    p.STEP_SEQ_ID;
