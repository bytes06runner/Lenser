#!/bin/bash
# Fetch every Kaggle-held sealed set (second copy, re-audit M3). Run from the repo root.
set -u
ST=data/cache/sealed_copies
for k in lenser-p4-ladder-v1-gen-a lenser-p4-ladder-v1-gen-f6a lenser-p4-ladder-v1-gen-f6b lenser-p4-ladder-v1-gen-f5x; do
  [ -f $ST/$k/.done ] && continue
  mkdir -p $ST/$k && uvx --with six kaggle kernels output srijeetbanerjee/$k -p $ST/$k > $ST/$k.log 2>&1 && touch $ST/$k/.done
  echo "$(date '+%H:%M') $k exit=$?"
done
for d in lenser-ladder-genb-z; do
  [ -f $ST/$d/.done ] && continue
  mkdir -p $ST/$d && uvx --with six kaggle datasets download srijeetbanerjee/$d -p $ST/$d --unzip > $ST/$d.log 2>&1 && touch $ST/$d/.done
  echo "$(date '+%H:%M') $d exit=$?"
done
du -sh $ST/*/ 2>/dev/null
