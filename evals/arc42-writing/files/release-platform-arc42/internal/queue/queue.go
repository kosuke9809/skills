// Package queue は Redis のリストを使ったジョブキュー。
package queue

import (
	"context"
	"encoding/json"

	"github.com/redis/go-redis/v9"
)

type Queue struct{ c *redis.Client }

type Job struct{ Repo, Tag string }

func New(url string) *Queue {
	opt, _ := redis.ParseURL(url)
	return &Queue{c: redis.NewClient(opt)}
}

func (q *Queue) Push(ctx context.Context, name string, j Job) {
	b, _ := json.Marshal(j)
	q.c.LPush(ctx, name, b)
}

func (q *Queue) Pop(ctx context.Context, name string) Job {
	res, _ := q.c.BRPop(ctx, 0, name).Result()
	var j Job
	json.Unmarshal([]byte(res[1]), &j)
	return j
}
