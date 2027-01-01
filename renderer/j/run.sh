# render until the time budget ends; finished videos are marked .ok so nothing repeats
export END=$(( $(date +%s) + $1 ))
xargs -P2 -I{} sh -c '[ $(date +%s) -lt $END ] && bash /home/claude/trap/j/one.sh {}' < /tmp/slugs >> /home/claude/trap/j/batch.log 2>&1
ls /home/claude/out/final/*.ok | wc -l; grep FAIL /home/claude/trap/j/batch.log
