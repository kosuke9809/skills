import { render, screen } from "@testing-library/react";
import UsersPage from "./page";

// 手書きのスタブで fetch を差し替えている
global.fetch = jest.fn(() =>
  Promise.resolve({ json: () => Promise.resolve([{ id: "1", name: "Alice" }]) })
) as jest.Mock;

test("ユーザー一覧を表示する", async () => {
  render(<UsersPage />);
  expect(await screen.findByText("Alice")).toBeInTheDocument();
});
