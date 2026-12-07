#!/bin/sh
# Downloads Loghub-2k with the corrected labels (logpai/loghub-2.0) into data/loghub-2k
set -e
for s in Apache BGL HDFS HPC Hadoop HealthApp Linux Mac OpenSSH OpenStack Proxifier Spark Thunderbird Zookeeper; do
  mkdir -p data/loghub-2k/$s
  for f in ${s}_2k.log ${s}_2k.log_structured_corrected.csv ${s}_2k.log_templates_corrected.csv; do
    curl -sfL "https://raw.githubusercontent.com/logpai/loghub-2.0/main/2k_dataset/$s/$f" -o data/loghub-2k/$s/$f
  done
done
echo "ok"
