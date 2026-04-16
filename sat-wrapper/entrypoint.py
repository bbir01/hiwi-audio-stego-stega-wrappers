import argparse
import sys
import shutil
from pathlib import Path
from tqdm import trange

from SAT.config.loader import ConfigLoader
from SAT.engine.runner import AnalysisRunner

# arguments
parser = argparse.ArgumentParser(prog="sts-sat", description="wrapper for 'Small Audio Tool'")
parser.add_argument("input", nargs="*")
parser.add_argument("--config", type=Path, help="YAML file")
args = parser.parse_args()

config_path = None
if args.config is None:
    config_path = Path("/opt/Analysis_Workspace/01_protocols/01_Baseline/protocol_baseline_full.yaml")
else:
    config_path = Path(args.config).resolve()

if not config_path.exists():
    print(f"config file not found: {config_path}", file=sys.stderr)
    sys.exit(1)

print(f"using sat config file '{config_path}'")

# resolve io paths
input_paths = [Path(o).resolve() for o in args.input]
output = Path("/opt/io/_output-sat").resolve()

if output.exists():
    shutil.rmtree(output)

# gather files
input_files = []
for inobj in input_paths:
    if inobj.exists():
        if inobj.is_dir():
            input_files += [f for f in inobj.glob("*") if f.is_file()]
        if inobj.is_file():
            input_files += [inobj]
    else:
        raise FileNotFoundError("input does not exist!")

if not len(input_files) > 0:
    raise ValueError("no inputs")

# SAT integration here...
config = ConfigLoader.load(config_path)

for i in trange(len(input_files), desc="files"):
    try:
        file = input_files[i]
        runner = AnalysisRunner(config)

        output_dir = output / file.name
        output_dir.mkdir(parents=True, exist_ok=True)
        runner.run(file, output_dir)
    except Exception as e:
        print(e)
