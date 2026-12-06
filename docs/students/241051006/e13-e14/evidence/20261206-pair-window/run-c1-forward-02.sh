#!/bin/bash
set -x
cd ~/241051006/e13-e14-ab-cross-8258787-20261206/repo || exit 1
docker image inspect sha256:0f4b24eb1435ef49f6a8a01a6afed25b60456342687c5241fb7ad0e4408deef6 --format "{{.Id}}" || exit 1
cp -r ../pair-window/a-return-20261206/reports work/e13-pair/a-formal-reports-20261206 || exit 1
OUT=work/e13-pair/C1-forward-02
E11E12_HOST_ROOT=$PWD python3 labs/e11e12/consumer.py \
  --repo data/clib-integration/repo \
  --target 29b81162e796c6efa45d2ad42db8b191a04f771f \
  --report work/e13-pair/a-formal-reports-20261206/incremental-check.json \
  --sha256 7ba7395fcb15e8db1f670fb943b5811f2551e2f1f923f3ac21070d65220d5b7f \
  --bundle work/e13-pair/a-formal-reports-20261206 \
  --profile clib-e3-posix \
  --image-id sha256:0f4b24eb1435ef49f6a8a01a6afed25b60456342687c5241fb7ad0e4408deef6 \
  --out "$OUT" > work/e13-pair/C1-forward-02-consume.json 2> work/e13-pair/C1-forward-02-consume.log
echo "CONSUMER_EXIT=$?" | tee work/e13-pair/C1-forward-02.exit
echo CHAIN02_DONE