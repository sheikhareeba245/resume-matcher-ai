SELECT
    s.name AS skill_name,
    COALESCE(c.verified_candidates, 0) AS verified_candidates,
    COALESCE(j.active_jobs, 0) AS active_jobs
FROM skills s

LEFT JOIN (
    SELECT
        skill_id,
        COUNT(DISTINCT candidate_id) AS verified_candidates
    FROM candidate_skills
    WHERE verified = 1
    GROUP BY skill_id
) c ON s.id = c.skill_id

LEFT JOIN (
    SELECT
        skill_id,
        COUNT(DISTINCT job_id) AS active_jobs
    FROM job_skills
    WHERE is_active = 1
    GROUP BY skill_id
) j ON s.id = j.skill_id

ORDER BY
    active_jobs DESC,
    skill_name ASC;
