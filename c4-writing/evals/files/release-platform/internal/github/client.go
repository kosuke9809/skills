// Package github は GitHub の Releases API でリリースを公開する。
package github

import (
	"context"

	gh "github.com/google/go-github/v66/github"
)

type Client struct{ c *gh.Client }

func New(token string) *Client { return &Client{c: gh.NewClient(nil).WithAuthToken(token)} }

func (c *Client) PublishRelease(ctx context.Context, repo, tag string) {
	c.c.Repositories.CreateRelease(ctx, "example", repo, &gh.RepositoryRelease{TagName: &tag})
}
