# usage: merge.sh PR -- merge only when checks exist and all pass
R=DomKoe/BenchmarkPython
for i in $(seq 40); do
	n=$(gh pr view "$1" -R $R --json statusCheckRollup -q '.statusCheckRollup|length')
	[ "$n" -ge 4 ] && break
	sleep 15
done
[ "$n" -ge 4 ] || { echo "PR $1: checks never appeared, not merged"; exit 1; }
gh pr checks "$1" -R $R --watch --interval 30 >/dev/null || { echo "PR $1: checks failed, not merged"; exit 1; }
gh pr merge "$1" -R $R --merge --delete-branch && gh pr view "$1" -R $R --json state -q .state
