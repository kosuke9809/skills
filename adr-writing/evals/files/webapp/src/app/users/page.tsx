"use client";
import useSWR from "swr";
import { fetcher } from "@/lib/fetcher";

const PAGE_SIZE = 20;

export default function UsersPage() {
  const { data } = useSWR(`/api/users?limit=${PAGE_SIZE}`, fetcher);
  return <ul>{data?.map((u: { id: string; name: string }) => <li key={u.id}>{u.name}</li>)}</ul>;
}
