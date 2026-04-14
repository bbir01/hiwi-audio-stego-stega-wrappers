from __future__ import annotations
import argparse
from dataclasses import dataclass
import json
from loguru import logger
import numpy as np
from pathlib import Path
import shutil
import soundfile as sf
from tqdm import trange

import faulthandler
faulthandler.enable()

# modified version of TAF WavFile handler
@dataclass
class WavFile:
    samplerate: int
    samples: np.ndarray
    path: Path

    @staticmethod
    def load(path: Path) -> WavFile:
        samples, fs = sf.read(path, dtype='float32')
        return WavFile(samplerate=fs, samples=samples, path=path)

    def save_steganography_file(self, output_path: Path, a_samples: np.ndarray, suffix: str | None = None):
        sf.write(file=output_path / self._steganography_filename(suffix), data=a_samples, samplerate=self.samplerate)
        return self._steganography_filename(suffix)

    def _steganography_filename(self, suffix: str | None = None):
        return "{0}_{2}{1}".format(self.path.stem, self.path.suffix, "stego-" + (suffix if suffix is not None else ""))

from TAF.generator.generator import generate_random_message
from TAF.steganography_methods.factory import SteganographyMethodFactory
from TAF.metrics.factory import MetricFactory

# arguments
parser = argparse.ArgumentParser(prog="sts-taf", description="wrapper for 'The-A-Files'")
parser.add_argument("input", nargs="*")
args = parser.parse_args()

# to avoid SEGFAULTs
EXCLUDE = [
    ("ogg", 44100, "BlindSvdMethod"),
    ("ogg", 44100, "ImprovedPhaseCodingMethod"),
    ("ogg", 44100, "PhaseCodingMethod"),
    ("ogg", 44100, "DsssMethod"),
    ("ogg", 44100, "LsbMethod"),
    ("ogg", 44100, "EchoMethod"),
    ("ogg", 44100, "DwtLsbMethod"),
    ("ogg", 44100, "FsvcMethod"),
    ("ogg", 44100, "DctB1Method"),
    ("ogg", 44100, "DctDeltaLsbMethod"),
    ("ogg", 44100, "PatchworkMultilayerMethod"),
    ("ogg", 44100, "NormSpaceMethod"),
    ("ogg", 44100, "PrimeFactorInterpolatedMethod"),
    ("ogg", 44100, "LwtMethod"),
    ("ogg", 44100, "ForegroundBackgroundSegmentationMethod"),
    ("ogg", 16000, "PrimeFactorInterpolatedMethod")
]

# resolve io paths
input_paths = [Path(o).resolve() for o in args.input]
output = Path("/opt/io/_output-taf").resolve()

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

# load files via soundfile lib
sound_files = [WavFile.load(f) for f in input_files]

# count stats for json log
def count_stats(table: list[dict], filter_samplerate=None):
    summary = {}
    for row in table:
        if filter_samplerate is not None:
            if row["samplerate"] != filter_samplerate:
                continue
        if not row["format"] in summary:
            summary[row["format"]] = {}
        if not row["method"] in summary[row["format"]]:
            summary[row["format"]][row["method"]] = {
                "inputs": 0,
                "outputs": 0,
                "recoverable": 0,
                "recoverable2": 0,
                "errors": 0
            }
        summary[row["format"]][row["method"]]["inputs"] += 1
        if row["output"] is not None:
            summary[row["format"]][row["method"]]["outputs"] += 1
        if row["recoverable"] is True:
            summary[row["format"]][row["method"]]["recoverable"] += 1
        if row["recoverable2"] is True:
            summary[row["format"]][row["method"]]["recoverable2"] += 1
        if row["error"] is not None:
            summary[row["format"]][row["method"]]["errors"] += 1
    return summary

# csv tables
def gen_csv(table, samplerate: int):
    output_stats = count_stats(table, samplerate)
    csv_head = f"method/format"
    for key in output_stats.keys():
        csv_head = f"{csv_head},{key} recoverable,{key} recoverable2,{key} total"
    csv_head = f"{csv_head},sum,sum2,sum total\n"

    formats = list(output_stats.keys())
    if len(formats) == 0:
        return csv_head
    methods = list(output_stats[formats[0]].keys())

    csv_table = np.zeros((len(formats), len(methods), 3), dtype=int)

    for fi, fmt in enumerate(formats):
        for mi, mtd in enumerate(methods):
            csv_table[fi, mi, 0] = output_stats[fmt][mtd]["recoverable"]
            csv_table[fi, mi, 1] = output_stats[fmt][mtd]["recoverable2"]
            csv_table[fi, mi, 2] = output_stats[fmt][mtd]["inputs"]

    csv_table = csv_table.transpose(1, 0, 2)
    csv_table = csv_table.reshape(len(methods), len(formats) * 3)

    sum1 = csv_table[:, 0::3].sum(axis=1)
    sum2 = csv_table[:, 1::3].sum(axis=1)
    sum3 = csv_table[:, 2::3].sum(axis=1)
    col_sums = csv_table.sum(axis=0)

    csv_table = np.column_stack((methods, csv_table))
    csv_table = np.column_stack((csv_table, sum1, sum2, sum3))

    csv_table = np.vstack((csv_table, np.concatenate((["sum"], col_sums.astype(str), [sum1.sum(), sum2.sum(), sum3.sum()])).reshape(1, -1)))

    return csv_head + "\n".join(",".join(row) for row in csv_table)

output_table = []

for i in trange(len(sound_files), desc="files"):
    file = sound_files[i]
    secret_msg = generate_random_message(length=10)

    #logger.info("{} {} - {} {}", "-" * 20, file.path, secret_msg, "-" * 20)

    stego_methods = SteganographyMethodFactory.get_all(file.samplerate)
    stego_metrics = MetricFactory.get_all()

    for j in trange(len(stego_methods), desc="methods", leave=False):
        method = stego_methods[j]

        # default json log entry
        c_data = {
            "input": file.path.name,
            "message": "".join(map(str, secret_msg)),
            "format": file.path.suffix.split(".")[1].lower() if file.path.suffix is not None and str(file.path.suffix).startswith(".") else None,
            "samplerate": file.samplerate,
            "method": type(method).__name__,
            "recoverable": None,
            "recoverable2": None,
            "output": None,
            "error": None,
            "metrics": {}
        }

        # skip if excluded
        if (c_data["format"], c_data["samplerate"], c_data["method"]) in EXCLUDE:
            c_data["error"] = "SEGFAULT"
            output_table.append(c_data)
            continue

        try:
            # embed the message
            secret_data = method.encode(data=file.samples, message=secret_msg)

            # extract the message (the embedding has not yet been written to the file)
            decoded_message = method.decode(secret_data, len(secret_msg))

            # check embedding
            c_data["recoverable"] = np.array_equal(secret_msg, decoded_message)

            # write embed to file
            output.mkdir(exist_ok=True)
            file.samples = secret_data

            o = file.save_steganography_file(output, file.samples, type(method).__name__)
            c_data["output"] = o

            # re-check written output file for message
            check = WavFile.load(output / o)
            check_message = method.decode(check.samples, len(secret_msg))
            c_data["recoverable2"] = np.array_equal(secret_msg, check_message)

            # TODO: apply more tests here using metrics...
            # for k in trange(len(stego_metrics), desc="metrics", leave=False):
            #     metric = stego_metrics[k]
            #     metric_id = type(metric).__name__
            # 
            #     c_data["metrics"][metric_id] = None
            #     try:
            #         c_data["metrics"][metric_id] = metric.calculate(file.samples, check.samples, file.samplerate).tolist()
            #     except Exception as e:
            #         c_data["metrics"][metric_id] = str(e)
        except Exception as e:
            c_data["error"] = str(e)
            #logger.opt(exception=e).error("Err : {}", method.type())
        
        output_table.append(c_data)

    output.mkdir(exist_ok=True)
    with open(output / "_log.json", "w") as fhandle:
        output_stats = count_stats(output_table)
        json.dump({
            "summary": output_stats,
            "table": output_table
        }, fhandle, indent=4)

        fhandle.close()
    
    with open(output / "_tab16000.csv", "w") as fhandle:
        fhandle.write(gen_csv(output_table, 16000))
        fhandle.close()
    with open(output / "_tab44100.csv", "w") as fhandle:
        fhandle.write(gen_csv(output_table, 44100))
        fhandle.close()
