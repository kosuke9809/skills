// Package store はリリースと承認の状態を PostgreSQL に保存する。
package store

import (
	"context"

	"github.com/jackc/pgx/v5/pgxpool"
)

type Store struct{ pool *pgxpool.Pool }

type Release struct{ ID, Repo, Tag string }

func New(url string) *Store {
	pool, _ := pgxpool.New(context.Background(), url)
	return &Store{pool: pool}
}

func (s *Store) SaveRelease(ctx context.Context, repo, tag string) {
	s.pool.Exec(ctx, "INSERT INTO releases (repo, tag) VALUES ($1, $2)", repo, tag)
}

func (s *Store) Approve(ctx context.Context, id string) Release {
	var r Release
	s.pool.QueryRow(ctx, "UPDATE releases SET approved = true WHERE id = $1 RETURNING id, repo, tag", id).Scan(&r.ID, &r.Repo, &r.Tag)
	return r
}
