#!/usr/bin/env python3
"""
Ralph Wiggum Reasoning Loop Runner
Implements the Claude reasoning loop for Silver Tier using the Ralph Wiggum pattern.

This script processes files in /Needs_Action, analyzes them with the Task Analyzer,
creates detailed Plan.md files in /Plans with steps, checkboxes, and priorities,
and iterates until all tasks are complete or a maximum number of iterations is reached.
"""

import os
import sys
import time
import shutil
from pathlib import Path
import re
from datetime import datetime


def process_needs_action_files():
    """
    Process all files in /Needs_Action using Task Analyzer and create Plan.md in /Plans
    """
    needs_action_path = Path("Needs_Action")
    plans_path = Path("Plans")
    done_path = Path("Done")
    
    # Create directories if they don't exist
    needs_action_path.mkdir(exist_ok=True)
    plans_path.mkdir(exist_ok=True)
    done_path.mkdir(exist_ok=True)
    
    # Get all files in Needs_Action
    files = list(needs_action_path.glob("*"))
    
    if not files:
        print("No files found in Needs_Action to process.")
        return False
    
    processed_any = False
    
    for file_path in files:
        if file_path.is_file():
            print(f"Processing file: {file_path.name}")
            
            # Read the file content
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Analyze the file with Task Analyzer (simulated)
            analysis_result = analyze_with_task_analyzer(content, file_path.name)
            
            # Create a detailed Plan.md in /Plans
            plan_filename = f"Plan_{file_path.stem}_{int(time.time())}.md"
            plan_path = plans_path / plan_filename
            
            create_detailed_plan(plan_path, file_path.name, analysis_result, content)
            
            # Move the processed file to /Done
            done_file_path = done_path / file_path.name
            shutil.move(str(file_path), str(done_file_path))
            
            print(f"Processed {file_path.name}, moved to Done, plan created: {plan_filename}")
            processed_any = True
    
    return processed_any


def analyze_with_task_analyzer(content, filename):
    """
    Simulate analysis with Task Analyzer skill
    In a real implementation, this would interface with the actual Task Analyzer
    """
    print(f"Analyzing {filename} with Task Analyzer...")
    
    # Simple analysis based on content
    analysis = {
        'type': 'unknown',
        'priority': 'medium',
        'estimated_steps': 3,
        'dependencies': [],
        'tags': []
    }
    
    # Determine type based on content
    content_lower = content.lower()
    if 'sales' in content_lower or 'client' in content_lower or 'project' in content_lower:
        analysis['type'] = 'business_development'
        analysis['priority'] = 'high'
        analysis['tags'] = ['sales', 'client', 'business']
    elif 'urgent' in content_lower:
        analysis['type'] = 'urgent_task'
        analysis['priority'] = 'high'
        analysis['tags'] = ['urgent']
    elif 'payment' in content_lower or 'invoice' in content_lower:
        analysis['type'] = 'financial'
        analysis['priority'] = 'high'
        analysis['tags'] = ['payment', 'finance']
    else:
        analysis['type'] = 'general_task'
        analysis['tags'] = ['general']
    
    # Estimate steps based on complexity
    word_count = len(content.split())
    if word_count > 500:
        analysis['estimated_steps'] = 5
    elif word_count > 200:
        analysis['estimated_steps'] = 4
    else:
        analysis['estimated_steps'] = 3
    
    return analysis


def create_detailed_plan(plan_path, original_filename, analysis, original_content):
    """
    Create a detailed Plan.md file with steps, checkboxes, and priorities
    """
    # Generate steps based on analysis
    steps = generate_steps(analysis, original_filename)
    
    # Create the plan content with YAML frontmatter
    plan_content = f"""# Plan for {original_filename}

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Original file: {original_filename}
Analysis type: {analysis['type']}
Priority: {analysis['priority']}
Estimated steps: {analysis['estimated_steps']}
Tags: {', '.join(analysis['tags'])}

## Task Overview

{original_content[:500]}{'...' if len(original_content) > 500 else ''}

## Detailed Steps

"""
    
    # Add steps with checkboxes and priorities
    for i, step in enumerate(steps, 1):
        status = "[ ]"  # Unchecked by default
        priority_marker = f"**Priority: {step['priority']}**"
        plan_content += f"{i}. {status} {step['description']} {priority_marker}\n"
        if step.get('details'):
            plan_content += f"   - {step['details']}\n"
        plan_content += "\n"
    
    # Add completion criteria
    plan_content += f"""
## Completion Criteria

- [ ] All steps above are completed
- [ ] Task analyzer confirms completion
- [ ] Human review approved (if required)
- [ ] TASK_COMPLETE promise fulfilled

## Notes

Additional notes and considerations for this task.

"""
    
    # Write the plan to file
    with open(plan_path, 'w', encoding='utf-8') as f:
        f.write(plan_content)


def generate_steps(analysis, filename):
    """
    Generate steps based on the analysis
    """
    steps = []
    
    if analysis['type'] == 'business_development':
        steps.extend([
            {
                'description': 'Review business opportunity details',
                'priority': 'high',
                'details': f'Analyze the content of {filename} for business potential'
            },
            {
                'description': 'Research client/project background',
                'priority': 'high',
                'details': 'Gather information about the client or project mentioned'
            },
            {
                'description': 'Draft initial response or proposal',
                'priority': 'high',
                'details': 'Create a professional response based on requirements'
            },
            {
                'description': 'Submit for human approval',
                'priority': 'medium',
                'details': 'Send draft to relevant stakeholders for review'
            },
            {
                'description': 'Follow up on approval status',
                'priority': 'low',
                'details': 'Track approval progress and address feedback'
            }
        ])
    elif analysis['type'] == 'urgent_task':
        steps.extend([
            {
                'description': 'Assess urgency level',
                'priority': 'critical',
                'details': f'Determine the actual urgency of {filename}'
            },
            {
                'description': 'Identify resources needed',
                'priority': 'high',
                'details': 'Determine what resources are required to address the issue'
            },
            {
                'description': 'Execute immediate actions',
                'priority': 'critical',
                'details': 'Perform urgent actions as needed'
            },
            {
                'description': 'Notify relevant parties',
                'priority': 'high',
                'details': 'Inform stakeholders about status and actions taken'
            }
        ])
    elif analysis['type'] == 'financial':
        steps.extend([
            {
                'description': 'Verify payment/invoice details',
                'priority': 'high',
                'details': f'Check accuracy of financial information in {filename}'
            },
            {
                'description': 'Cross-reference with records',
                'priority': 'high',
                'details': 'Compare against existing financial records'
            },
            {
                'description': 'Process payment or flag discrepancies',
                'priority': 'high',
                'details': 'Handle payment or escalate issues as needed'
            },
            {
                'description': 'Update financial tracking systems',
                'priority': 'medium',
                'details': 'Record transaction in accounting systems'
            }
        ])
    else:  # general_task
        steps.extend([
            {
                'description': 'Analyze task requirements',
                'priority': 'medium',
                'details': f'Determine what needs to be done for {filename}'
            },
            {
                'description': 'Plan execution approach',
                'priority': 'medium',
                'details': 'Develop a strategy for completing the task'
            },
            {
                'description': 'Execute planned actions',
                'priority': 'medium',
                'details': 'Carry out the planned steps'
            }
        ])
    
    return steps


def ralph_wiggum_loop(max_iterations=10):
    """
    Main Ralph Wiggum reasoning loop
    """
    print("Starting Ralph Wiggum Reasoning Loop...")
    print(f"Max iterations: {max_iterations}")
    
    iteration = 0
    
    while iteration < max_iterations:
        print(f"\n--- Iteration {iteration + 1} ---")
        
        # Process all files in Needs_Action
        processed_any = process_needs_action_files()
        
        if not processed_any:
            print("No files to process in this iteration.")
            # Check if we should exit early
            needs_action_path = Path("Needs_Action")
            if not list(needs_action_path.glob("*")):
                print("No more files in Needs_Action. Loop complete!")
                break
        
        # Increment iteration counter
        iteration += 1
        
        # Small delay to prevent rapid looping
        time.sleep(1)
    
    print(f"\nRalph Wiggum Loop completed after {iteration} iteration(s).")
    print("TASK_COMPLETE")


def main():
    """
    Main entry point for the script
    """
    # Parse command line arguments
    max_iterations = 10  # Default
    
    for i, arg in enumerate(sys.argv):
        if arg == "--max-iterations" and i + 1 < len(sys.argv):
            try:
                max_iterations = int(sys.argv[i + 1])
            except ValueError:
                print(f"Invalid iteration count: {sys.argv[i + 1]}")
                sys.exit(1)
    
    # Run the Ralph Wiggum loop
    ralph_wiggum_loop(max_iterations)


if __name__ == "__main__":
    main()