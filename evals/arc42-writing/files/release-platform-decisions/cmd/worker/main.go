package main

import (
	"context"
	"os"

	"example.com/release-platform/internal/github"
	"example.com/release-platform/internal/notify"
	"example.com/release-platform/internal/queue"
)

func main() {
	q := queue.New(os.Getenv("REDIS_URL"))
	gh := github.New(os.Getenv("GITHUB_TOKEN"))
	n := notify.New(os.Getenv("SLACK_WEBHOOK_URL"))
	for {
		job := q.Pop(context.Background(), "publish-jobs")
		gh.PublishRelease(context.Background(), job.Repo, job.Tag)
		n.Published(context.Background(), job.Repo, job.Tag)
	}
}
