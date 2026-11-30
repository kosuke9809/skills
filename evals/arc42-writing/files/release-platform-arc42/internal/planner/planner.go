// Package planner は承認済みのリリースから公開ジョブを組み立て、キューに登録する。
package planner

import (
	"context"

	"example.com/release-platform/internal/queue"
	"example.com/release-platform/internal/store"
)

type Planner struct{ q *queue.Queue }

func New(q *queue.Queue) *Planner { return &Planner{q: q} }

func (p *Planner) Plan(ctx context.Context, rel store.Release) {
	p.q.Push(ctx, "publish-jobs", queue.Job{Repo: rel.Repo, Tag: rel.Tag})
}
