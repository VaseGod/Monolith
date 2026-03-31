import os
import subprocess
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(message)s')
logger = logging.getLogger(__name__)

class ReviewerAgent:
    """
    Executes in a highly secure, sandboxed container to assess coder agent pull
    requests. Triggers continuous integration checks prior to conditionally merging.
    """
    def __init__(self, base_repo_path: str):
        self.base_repo_path = Path(base_repo_path).resolve()
        
    def review_and_merge(self, task_id: str, target_branch: str = "main") -> bool:
        """
        Orchestrates the review flow: accesses worktree, runs test suite, checks for 
        regressions, and conditionally applies a Git merge.
        """
        branch_name = f"task/{task_id}"
        worktree_path = self.base_repo_path / ".worktrees" / task_id
        
        if not worktree_path.exists():
            logger.error(f"Target worktree '{task_id}' not found at {worktree_path}.")
            return False
            
        logger.info(f"Initiating security and integration review on branch: {branch_name}")
        
        # Guard: Evaluate Test Suitability 
        if not self._run_tests(worktree_path):
            logger.error(f"Test evaluation failed for task '{task_id}'. Merge sequence aborted.")
            return False
            
        logger.info(f"Validation successful for task '{task_id}'. Progressing to main branch merge.")
        
        # Merge Operation
        if not self._merge_branch(branch_name, target_branch):
            logger.error(f"Merge execution failed from {branch_name} -> {target_branch}.")
            return False
            
        logger.info(f"CI/CD loop completed: Successfully merged {branch_name} into {target_branch}.")
        return True
        
    def _run_tests(self, worktree_path: Path) -> bool:
        """
        Triggers `pytest` in sandboxed context to validate subagent logic.
        """
        try:
            result = subprocess.run(
                ["pytest", "tests/"],
                cwd=worktree_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                logger.info("Pytest sequence concluded with zero errors.")
                return True
            else:
                logger.error(f"Pytest identified critical failures:\n{result.stdout}\n{result.stderr}")
                return False
                
        except FileNotFoundError:
            logger.critical("Dependency error: 'pytest' not found in container environment.")
            return False
        except Exception as e:
            logger.error(f"Unexpected runtime error during unit testing: {str(e)}")
            return False
            
    def _merge_branch(self, source_branch: str, target_branch: str) -> bool:
        """
        Rebases or applies PR conditional tracking back into the host target architecture.
        """
        try:
            # Shift context to target branch cleanly
            subprocess.run(
                ["git", "checkout", target_branch],
                cwd=self.base_repo_path,
                check=True,
                capture_output=True
            )
            
            # Commit merge without fast-forwarding to preserve swarm event history
            subprocess.run(
                ["git", "merge", source_branch, "--no-ff", "-m", f"Reviewer PR Approved: Auto-merge {source_branch} -> {target_branch}"],
                cwd=self.base_repo_path,
                check=True,
                capture_output=True,
                text=True
            )
            
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Git merge protocol conflicted or faulted: {e.stderr}")
            
            # Rollback sequence
            logger.warning("Initiating rollback (merge abort)...")
            subprocess.run(
                ["git", "merge", "--abort"],
                cwd=self.base_repo_path,
                capture_output=True
            )
            return False
