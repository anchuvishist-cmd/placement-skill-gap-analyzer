from skill_engine.roles import JOB_ROLES


def get_all_skills() -> list[str]:
    """Return ordered unique skills across all configured job roles."""
    seen = set()
    skills = []
    for role_data in JOB_ROLES.values():
        for skill in role_data["required_skills"]:
            if skill not in seen:
                seen.add(skill)
                skills.append(skill)
    return skills


def _gap_status(gap: int) -> str:
    if gap <= 0:
        return "Ready"
    if gap <= 2:
        return "Needs Practice"
    return "Priority"


def analyze_skill_gap(student_skills: dict, target_role: str) -> dict:
    """
    Compare student skill proficiency (0-5) against target role requirements (0-5).
    Skill Gap = max(0, Required Level - Current Level)
    """
    if target_role not in JOB_ROLES:
        raise ValueError(f"Unsupported role '{target_role}'. Available: {list(JOB_ROLES.keys())}")

    role_data = JOB_ROLES[target_role]
    required_skills = role_data["required_skills"]
    tips = role_data["tips"]

    comparison = []
    gaps_to_fix = []

    total_required = sum(required_skills.values())
    total_covered = 0
    total_gap = 0
    skills_ready_count = 0

    for skill, req_level in required_skills.items():
        current_level = int(student_skills.get(skill, 0))
        current_level = max(0, min(5, current_level))

        gap = max(0, req_level - current_level)
        covered = min(current_level, req_level)
        total_covered += covered
        total_gap += gap
        if gap == 0:
            skills_ready_count += 1

        status = _gap_status(gap)
        row = {
            "skill": skill,
            "current_level": current_level,
            "required_level": req_level,
            "gap": gap,
            "status": status,
            "recommendation": tips.get(skill, f"Practice {skill} fundamentals and build a mini project."),
        }
        comparison.append(row)

        if gap > 0:
            gaps_to_fix.append(row)

    gaps_to_fix.sort(key=lambda item: (item["gap"], item["required_level"]), reverse=True)

    roadmap = []
    total_weeks = 0
    for priority, item in enumerate(gaps_to_fix, start=1):
        est_weeks = max(1, item["gap"] * 2)
        total_weeks += est_weeks
        roadmap.append(
            {
                "priority": priority,
                "skill": item["skill"],
                "current_level": item["current_level"],
                "required_level": item["required_level"],
                "gap": item["gap"],
                "severity": item["status"],
                "estimated_weeks": est_weeks,
                "recommended_action": item["recommendation"],
            }
        )

    readiness_pct = round((total_covered / total_required) * 100, 1) if total_required > 0 else 100.0

    return {
        "target_role": target_role,
        "role_summary": role_data.get("summary", ""),
        "role_readiness_pct": readiness_pct,
        "total_gap": total_gap,
        "skills_ready_count": skills_ready_count,
        "total_skills_count": len(required_skills),
        "estimated_weeks": total_weeks,
        "comparison": comparison,
        "learning_roadmap": roadmap,
    }


def compare_all_roles(student_skills: dict) -> list[dict]:
    """Score the student's skills across every role and rank best-fit first."""
    matches = []
    for role_name in JOB_ROLES:
        analysis = analyze_skill_gap(student_skills, role_name)
        matches.append(
            {
                "role": role_name,
                "summary": analysis["role_summary"],
                "readiness_pct": analysis["role_readiness_pct"],
                "total_gap": analysis["total_gap"],
                "skills_ready_count": analysis["skills_ready_count"],
                "total_skills_count": analysis["total_skills_count"],
            }
        )
    matches.sort(key=lambda item: (item["readiness_pct"], -item["total_gap"]), reverse=True)
    return matches


if __name__ == "__main__":
    sample_student_skills = {
        "Python": 4,
        "SQL": 3,
        "Excel": 4,
        "Statistics": 2,
        "Power BI": 0,
    }

    report = analyze_skill_gap(sample_student_skills, "Data Analyst")
    print(f"Target Role: {report['target_role']} | Readiness: {report['role_readiness_pct']}% | Est. Prep: {report['estimated_weeks']} weeks\n")
    print("--- Skill Comparison ---")
    for item in report["comparison"]:
        print(
            f"{item['skill']:14} | Current: {item['current_level']}/5 | "
            f"Required: {item['required_level']}/5 | Gap: {item['gap']} | {item['status']}"
        )
    print("\n--- Best-Fit Roles ---")
    for match in compare_all_roles(sample_student_skills):
        print(f"{match['role']:18} | Readiness: {match['readiness_pct']}% | Total Gap: {match['total_gap']}")
