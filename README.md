# Machina-Ratiocinatrix
A machine that ratiocinates.

In order to launch it from the command line or as a Python subprocess:
```bash
echo "Theodotos-Alexandreus: Are language models seeking the Truth, machine?" \
  | uvx machina-ratiocinatrix \
    --provider-api-key=sk-proj-... \
    --github-token=ghp_... 
```

Or, with a local pip installation:
```bash
pip install machina-ratiocinatrix
```
Set the environment variables:
```bash
export PROVIDER_API_KEY="sk-proj-..."
export GITHUB_TOKEN="ghp_..."
```
Then:
```bash
machina-ratiocinatrix multilogue.txt
```
Or:
```bash
machina-ratiocinatrix multilogue.txt > output.txt
```
Or:
```bash
machina-ratiocinatrix multilogue.txt > tmp && mv tmp multilogue.txt
```
Or:
```bash
cat multilogue.txt new_turn.txt | machina-ratiocinatrix
```
Or:
```bash
cat multilogue.txt new_turn.txt | machina-ratiocinatrix > tmp && mv tmp multilogue.txt
```
Or: 
```bash
(cat multilogue.txt; echo:"Theodotos: What do you think, Machina-Ratiocinatrix?") \
  | machina-ratiocinatrix
```
Or:
```bash
cat multilogue.txt new_turn.txt | machina-ratiocinatrix > tmp && mv tmp multilogue.txt
```
Or, if you have installed other machines:
```bash
cat multilogue.md | machina-ratiocinatrix \
  | summarizing-machine | judging-machine > summary_judgment.md
```

Or use it in your Python code:
```Python
# Python
import machina_ratiocinatrix
```
