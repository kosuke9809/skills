// Package notify は公開の完了を Slack の Incoming Webhook に通知する。
package notify

import (
	"context"

	"github.com/slack-go/slack"
)

type Notifier struct{ webhookURL string }

func New(url string) *Notifier { return &Notifier{webhookURL: url} }

func (n *Notifier) Published(ctx context.Context, repo, tag string) {
	slack.PostWebhookContext(ctx, n.webhookURL, &slack.WebhookMessage{Text: repo + " " + tag + " を公開しました"})
}
