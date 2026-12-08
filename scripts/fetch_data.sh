#!/usr/bin/env bash
# Public name and ZIP tables used by the identity-match study.
set -euo pipefail
mkdir -p data/raw && cd data/raw
curl -sSfO https://raw.githubusercontent.com/fivethirtyeight/data/master/most-common-name/surnames.csv   # Census 2000 surnames with Hispanic share
curl -sSfO https://raw.githubusercontent.com/hadley/data-baby-names/master/baby-names.csv                 # SSA first names by year, 1880-2008
curl -sSfO https://raw.githubusercontent.com/carltonnorthern/nicknames/master/names.csv                  # nickname pairs
curl -sSfO https://raw.githubusercontent.com/scpike/us-state-county-zip/master/geo-data.csv              # ZIP codes by state
