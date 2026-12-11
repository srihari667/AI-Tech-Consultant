
import json
from pathlib import Path

from agents.transcript_analyst import analyze_transcript
from agents.scope_agent import create_scope
from agents.estimation_agent import estimate_project
from agents.proposal_agent import create_proposal
from agents.change_agent import compare_scope
from agents.approval_agent import review_proposal
from knowledge_client import ask_knowledge_brain


BASE_DIR = Path(__file__).parent
TRANSCRIPTS_DIR = BASE_DIR / "data" / "transcripts"
OUTPUT_DIR = BASE_DIR / "data" / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def read_transcript(filename):
    file_path = TRANSCRIPTS_DIR / filename
    return file_path.read_text(encoding="utf-8")


def save_output(filename, data):
    file_path = OUTPUT_DIR / filename

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def run_pipeline():
    print("\nAI TECH CONSULTANT - TASK 3")
    print("Starting meeting-to-scope pipeline...\n")

    # STEP 1: Read and analyze meetings
    meeting_files = [
        "meeting1.txt",
        "meeting2.txt",
        "meeting3.txt"
    ]

    analyses = {}

    for filename in meeting_files:
        transcript = read_transcript(filename)
        analyses[filename] = analyze_transcript(transcript)
        print(f"Analyzed: {filename}")

    # STEP 2: Create original scope from Meeting 1
    original_scope = create_scope(analyses["meeting1.txt"])

    # STEP 3: Check original requirements with Knowledge Brain
    feasibility_results = []

    for requirement in original_scope["project_requirements"]:
        result = ask_knowledge_brain(requirement)

        feasibility_results.append({
            "requirement": requirement,
            "knowledge_brain_result": result
        })

    # STEP 4: Combine information from all meetings
    combined_analysis = {
        "requirements": (
            analyses["meeting1.txt"]["requirements"]
            + analyses["meeting2.txt"]["requirements"]
            + analyses["meeting3.txt"]["requirements"]
        ),

        "removed_requirements": (
            analyses["meeting1.txt"]["removed_requirements"]
            + analyses["meeting2.txt"]["removed_requirements"]
            + analyses["meeting3.txt"]["removed_requirements"]
        ),

        "decisions": (
            analyses["meeting1.txt"]["decisions"]
            + analyses["meeting2.txt"]["decisions"]
            + analyses["meeting3.txt"]["decisions"]
        ),

        "constraints": (
            analyses["meeting1.txt"]["constraints"]
            + analyses["meeting2.txt"]["constraints"]
            + analyses["meeting3.txt"]["constraints"]
        ),

        "open_questions": (
            analyses["meeting1.txt"]["open_questions"]
            + analyses["meeting2.txt"]["open_questions"]
            + analyses["meeting3.txt"]["open_questions"]
        ),

        "commitments": (
            analyses["meeting1.txt"]["commitments"]
            + analyses["meeting2.txt"]["commitments"]
            + analyses["meeting3.txt"]["commitments"]
        )
    }

    # STEP 5: Create updated scope
    updated_scope = create_scope(combined_analysis)

    # STEP 6: Compare original and updated scope
    change_report = compare_scope(
        original_scope,
        updated_scope
    )

    # STEP 7: Estimate development tasks
    estimation = estimate_project(updated_scope)

    # STEP 8: Create proposal
    proposal = create_proposal(
        updated_scope,
        estimation
    )

    # STEP 9: Human approval
    approval = review_proposal(proposal)

    # STEP 10: Save results
    save_output("meeting_analysis.json", analyses)
    save_output("original_scope.json", original_scope)
    save_output("feasibility_results.json", feasibility_results)
    save_output("updated_scope.json", updated_scope)
    save_output("change_report.json", change_report)
    save_output("estimation.json", estimation)
    save_output("proposal.json", approval)

    print("\nPipeline completed successfully!")
    print("Results saved in data/output/")
    print("Proposal status: Pending human approval")


if __name__ == "__main__":
    run_pipeline()
