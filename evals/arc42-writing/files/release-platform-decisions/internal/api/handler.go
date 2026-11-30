// Package api は開発者からのリリース作成・承認の HTTP 要求を受け付ける。
package api

import (
	"net/http"

	"example.com/release-platform/internal/planner"
	"example.com/release-platform/internal/store"
)

func NewHandler(st *store.Store, pl *planner.Planner) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /releases", func(w http.ResponseWriter, r *http.Request) {
		st.SaveRelease(r.Context(), r.FormValue("repo"), r.FormValue("tag"))
	})
	mux.HandleFunc("POST /releases/{id}/approve", func(w http.ResponseWriter, r *http.Request) {
		rel := st.Approve(r.Context(), r.PathValue("id"))
		pl.Plan(r.Context(), rel)
	})
	return mux
}
