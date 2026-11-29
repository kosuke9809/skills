package main

import (
	"log"
	"net/http"
	"os"

	"example.com/release-platform/internal/api"
	"example.com/release-platform/internal/planner"
	"example.com/release-platform/internal/queue"
	"example.com/release-platform/internal/store"
)

func main() {
	st := store.New(os.Getenv("DATABASE_URL"))
	q := queue.New(os.Getenv("REDIS_URL"))
	pl := planner.New(q)
	h := api.NewHandler(st, pl)
	log.Fatal(http.ListenAndServe(":8080", h))
}
