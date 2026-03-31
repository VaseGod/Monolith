import os
import subprocess
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(message)s')
logger = logging.getLogger(__name__)

class WorktreeManager:
    """
    Automates deployment and teardown of Git Worktrees to prevent concurrent 
    execution conflicts among swarm agents.
    """
    def __init__(self, base_repo_path: str):
        self.base_repo_path = Path(base_repo_path).resolve()
        self.worktrees_dir = self.base_repo_path / ".worktrees"
        
        if not self.worktrees_dir.exists():
            self.worktrees_dir.mkdir(parents=True, exist_ok=True)
            
    def create_worktree(self, task_id: str, base_branch: str = "main") -> Path:
        """
        Provisions a new isolated git worktree for a specific task.
        """
        branch_name = f"task/{task_id}"
        worktree_path = self.worktrees_dir / task_id
        
        if worktree_path.exists():
            logger.warning(f"Worktree for task '{task_id}' already exists at {worktree_path}")
            return worktree_path
            
        try:
            # Create a new branch from base_branch and initialize a new isolated physical clone
            cmd = [
                "git", "worktree", "add", "-b", branch_name, 
                str(worktree_path), base_branch
            ]
            
            subprocess.run(
                cmd, 
                cwd=self.base_repo_path, 
                check=True,
                capture_output=True,
                text=True
            )
            
            logger.info(f"Successfully deployed worktree for '{task_id}' at {worktree_path}")
            return worktree_path
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to provision worktree. stderr: {e.stderr}")
            raise

    def teardown_worktree(self, task_id: str, force: bool = False):
        """
        Safely unlinks and removes an existing git worktree.
        """
        worktree_path = self.worktrees_dir / task_id
        
        if not worktree_path.exists():
            logger.warning(f"Worktree path {worktree_path} not found.")
            return
            
        try:
            cmd = ["git", "worktree", "remove", str(worktree_path)]
            if force:
                cmd.append("--force")
                
            subprocess.run(
                cmd,
                cwd=self.base_repo_path,
                check=True,
                capture_output=True,
                text=True
            )
            logger.info(f"Worktree for '{task_id}' successfully torn down.")
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to remove worktree: {e.stderr}")
            raise
