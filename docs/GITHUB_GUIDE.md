
# GitHub Collaboration Guide — Backgammon AI

## 1. Introduction

Git and GitHub are used to manage the project source code and coordinate development between the six team members.

Git tracks changes in the project.

GitHub hosts the repository online and allows team members to collaborate.

## 2. Repository Setup

One team member should create the GitHub repository.

Suggested repository name:

```text
backgammon-ai
```

Recommended settings:

- Visibility: Public or Private, depending on project requirements.
- Initialize with README: No, if the project already contains its README.
- Add .gitignore: No, if the project already contains it.
- License: Optional.

## 3. Uploading the Initial Project

Open a terminal in the project root directory.

Initialize Git:

```bash
git init
```

Set the main branch:

```bash
git branch -M main
```

Add project files:

```bash
git add .
```

Create the first commit:

```bash
git commit -m "Initial project structure"
```

Connect the GitHub repository:

```bash
git remote add origin https://github.com/YOUR-USERNAME/backgammon-ai.git
```

Upload the project:

```bash
git push -u origin main
```

Replace YOUR-USERNAME with the GitHub account username of the repository owner.

## 4. Add Team Members

The repository owner should:

1. Open the GitHub repository.
2. Navigate to Settings.
3. Open Collaborators or Collaborators and teams.
4. Add the GitHub usernames of the other five members.
5. Send invitations.

Each team member must accept the invitation.

## 5. Cloning the Repository

Every team member should clone the repository:

```bash
git clone https://github.com/YOUR-USERNAME/backgammon-ai.git
```

Navigate into the project:

```bash
cd backgammon-ai
```

## 6. Branching Strategy

Each member should work on a separate branch.

Suggested branch names:

| Member | Branch |
|---|---|
| Islam Soliman | feature/board-models |
| Saif Hossam | feature/dice-game |
| Ahmed Omar | feature/game-rules |
| Mohamed Al-Saudi | feature/ai-engine |
| Saif Khalifa | feature/gui |
| Zaid Wael | feature/integration-tests |

Create a branch:

```bash
git checkout -b feature/your-feature
```

Switch between branches:

```bash
git checkout main
```

List branches:

```bash
git branch
```

## 7. Daily Git Workflow

Before starting work, update the local main branch:

```bash
git checkout main
git pull origin main
```

Switch to your feature branch:

```bash
git checkout feature/your-feature
```

Merge the latest main changes into your branch:

```bash
git merge main
```

After making changes, check the modified files:

```bash
git status
```

Stage your changes:

```bash
git add .
```

Commit your work:

```bash
git commit -m "Implement board initialization"
```

Push your branch:

```bash
git push -u origin feature/your-feature
```

## 8. Pull Requests

After pushing a branch:

1. Open the GitHub repository.
2. Select Compare & Pull Request.
3. Set the base branch to main.
4. Set the compare branch to your feature branch.
5. Describe the changes.
6. Request a review.
7. Merge after approval and successful checks.

The main branch should contain only reviewed and integrated code.

## 9. Commit Message Examples

Use clear and descriptive commit messages.

Examples:

```text
Initial project structure

Implement board initialization

Add dice rolling functionality

Implement legal movement validation

Add bar entry rules

Implement bearing off logic

Develop heuristic AI evaluation

Create graphical board interface

Add automated tests

Fix move generation bugs

Update project documentation
```

## 10. Avoiding Merge Conflicts

A merge conflict occurs when Git cannot automatically combine changes.

To reduce conflicts:

- Avoid modifying the same files simultaneously.
- Communicate before changing shared interfaces.
- Pull recent changes regularly.
- Keep commits focused.
- Do not push directly to main.
- Review code before merging.

If a conflict occurs:

1. Open the conflicting file.
2. Find the conflict markers.
3. Decide which changes should remain.
4. Remove the conflict markers.
5. Test the result.
6. Stage the resolved file.
7. Commit the resolution.

Example conflict markers:

```text
<<<<<<< HEAD
Your changes
=======
Incoming changes
>>>>>>> branch-name
```

## 11. Important Git Commands

| Command | Purpose |
|---|---|
| git status | Show current changes |
| git add . | Stage changes |
| git commit -m "message" | Save a commit |
| git push | Upload commits |
| git pull | Download and integrate changes |
| git clone URL | Copy repository |
| git branch | List branches |
| git checkout branch | Switch branches |
| git merge branch | Merge another branch |
| git log --oneline | View commit history |
| git diff | View unstaged changes |

## 12. Important Rules

- Never upload virtual environments.
- Never upload __pycache__ folders.
- Never upload personal passwords or API keys.
- Never force-push to main.
- Never delete another member's work without coordination.
- Always test before creating a pull request.
- Keep the README updated.
- Communicate changes to shared interfaces.

## 13. Recommended Team Workflow

```text
         GitHub Repository
                |
                v
          Main Branch
                |
       +--------+--------+
       |        |        |
       v        v        v
    Member 1 Member 2 Member 3
       |        |        |
       v        v        v
    Feature  Feature  Feature
    Branch   Branch   Branch
       |        |        |
       +--------+--------+
                |
                v
          Pull Requests
                |
                v
          Code Reviews
                |
                v
          Merge to Main
                |
                v
          Integrated Game
```

## 14. Final Recommendation

Use feature branches and Pull Requests throughout development.

This keeps the main branch stable and makes collaboration between all six team members easier.

