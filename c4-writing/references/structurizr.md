# Structurizr の参照

DSL の書き方、検証と表示のコマンド、描画の点検項目。プロジェクトに既存の規約やコマンドがあれば、そちらを優先する。

## 書き方の約束

- `!identifiers hierarchical` を使い、識別子を `system.container.component` の形で参照する。既存の DSL が flat なら、それに合わせる。
- DSL は上から順に読まれる。関係で参照する識別子は、その行より前で定義しておく。
- 関係は、分かっている最も細かい単位（Container、Component）の間に書く。上位のビューには、Structurizr が**暗黙の関係**として自動で集約して表示する。同じ組み合わせの関係を上位でも明示的に書くと、図に二重に出ることがある。
- `technology` は、読んだコードや設定に現れる技術で書く（平文の HTTP なら `HTTP`、Webhook なら `HTTPS (Webhook)` など）。前段の TLS 終端など、確かめていない前提は報告で未確認と伝える。`"Planned"` の要素と関係は、決定に書かれた技術を使い、書かれていなければ空欄にして報告で尋ねる。
- ビューキーは必ず明示する。既存のキーがあればその命名に合わせ、なければ `SystemContext`、`Containers`、`Components-<Container名>` とする。
- ビューには `description` で、そのビューが答える問いを一文で書く。
- 新しいビューは `autoLayout` から始める。
- 外部システムには `"External"`、データストアには `"Database"` のタグを付ける。状態のタグ `"Planned"`（決定済みで未実装）と `"Retiring"`（廃止予定）は要素にも関係にも付け、`styles` で見分けられるようにする。

## 手動レイアウト

`autoLayout` のないビューは、Structurizr local で手で配置したもので、座標は DSL の隣の `workspace.json` に保存される。DSL を読み直すたびに、Structurizr が `workspace.json` から座標を写し直す。

- ビューはキーで対応づけられる。キーを変えると、そのビュー全体の配置が失われる。
- 要素はまず名前で対応づけられ、見つからなければ定義順に振られた内部 ID で対応づけられる。名前を変えると、その要素の配置が失われることがある。名前の変更と行の並べ替えを同時にすると、ほぼ確実に失われる。
- 名前を変えずに新しい要素を足すだけなら、どこに書いても既存の配置は保たれる。`workspace.json` の数値 ID は、途中に要素や Component を足すとずれるが、名前で照合されるので配置は崩れない。足した要素には座標がないので、人が local で配置して保存する。
- `workspace.json` は手で編集せず、消さない。

## L1・L2 の最小例

形を示すための架空の例である。名前、説明、`technology` の値は、対象のコードや設定から書く。

```structurizr
workspace "Order Service" "EC サイトの注文の受付から出荷指示までを担う" {

    !identifiers hierarchical

    model {
        customer = person "購入者" "商品を注文し、支払う。"

        payment = softwareSystem "決済代行" "クレジットカードの与信と売上確定を行う外部サービス。" {
            tags "External"
        }

        orders = softwareSystem "Order Service" "注文を受け付け、決済し、出荷を指示する。" {
            api = container "Storefront API" "注文の確定と照会を受け付ける。" "TypeScript, Fastify"
            fulfillment = container "Fulfillment Worker" "確定した注文の出荷指示を作る。" "TypeScript"
            broker = container "Event Broker" "注文イベントを仲介する。" "RabbitMQ" {
                tags "Database"
            }
            db = container "Order DB" "注文と出荷の状態を保存する。" "MySQL" {
                tags "Database"
            }
        }

        customer -> orders.api "注文を確定する" "HTTPS/JSON"
        orders.api -> payment "与信を取る" "HTTPS/REST"
        orders.api -> orders.db "注文を保存する" "SQL"
        orders.api -> orders.broker "注文確定イベントを発行する" "AMQP"
        orders.fulfillment -> orders.broker "注文確定イベントを購読する" "AMQP"
        orders.fulfillment -> orders.db "出荷の状態を更新する" "SQL"
    }

    views {
        systemContext orders "SystemContext" "Order Service は誰に使われ、何とつながっているか。" {
            include *
            autoLayout lr
        }

        container orders "Containers" "Order Service では何が動き、どう依存しているか。" {
            include *
            autoLayout lr
        }

        styles {
            element "Person" {
                shape person
            }
            element "External" {
                background #8c8c8c
                color #ffffff
            }
            element "Database" {
                shape cylinder
            }
            element "Planned" {
                border dashed
            }
            relationship "Planned" {
                style dashed
            }
            element "Retiring" {
                opacity 40
            }
            relationship "Retiring" {
                opacity 40
            }
        }
    }
}
```

`customer -> orders.api` と `orders.api -> payment` は、SystemContext ビューでは `customer -> orders`、`orders -> payment` として表示される。

## 決定済みで未実装の要素と、現状のビュー

上の例に、決定済みで未実装の検索サービスを足す例。要素と、それに伴う関係の両方に `"Planned"` を付ける。

```structurizr
search = container "Search API" "商品を全文検索する。" "Go" {
    tags "Planned"
}
```

```structurizr
orders.api -> orders.search "商品を検索する" "gRPC" {
    tags "Planned"
}
```

`"Planned"` の要素があるときは、それを除いた現状のビューを、元のビューのキーに `-AsIs` を付けて置く。要素を除くと、その要素につながる関係も図から消える。

```structurizr
container orders "Containers-AsIs" "Order Service で今動いている構成。" {
    include *
    exclude "element.tag==Planned"
    autoLayout lr
}
```

廃止が決まった要素には `"Retiring"` を付け、撤去が済んだら要素ごと消す。置き換えの決定（例：Event Broker を RabbitMQ から別の基盤へ移す）は、古い要素に `"Retiring"`、新しい要素に `"Planned"` を付け、両方の関係を書く。

## 同じモデルへの L3 の追加

問い「Storefront API の中で、注文確定イベントの発行をどの Component が担うか」に答える例。既存の Container に `{ }` を付けて Component を足し、Component 単位の関係とビューを足す。既存の識別子、要素名、ビューキーは変えない。

```structurizr
api = container "Storefront API" "注文の確定と照会を受け付ける。" "TypeScript, Fastify" {
    orderRoutes = component "Order Routes" "注文の確定と照会の HTTP 要求を受け付ける。" "Fastify plugin"
    checkout = component "Checkout" "与信、保存、イベント発行の順に注文を確定する。" "TypeScript module"
    orderRepository = component "Order Repository" "注文を永続化する。" "TypeScript module"
}
```

```structurizr
customer -> orders.api.orderRoutes "注文を確定する" "HTTPS/JSON"
orders.api.orderRoutes -> orders.api.checkout "確定を依頼する"
orders.api.checkout -> payment "与信を取る" "HTTPS/REST"
orders.api.checkout -> orders.api.orderRepository "注文を保存する"
orders.api.checkout -> orders.broker "注文確定イベントを発行する" "AMQP"
orders.api.orderRepository -> orders.db "注文を読み書きする" "SQL"
```

Component 単位の関係で置き換えた Container 単位の関係（`customer -> orders.api` など）は消す。L2 のビューには、Component 単位の関係から集約された暗黙の関係として同じ矢印が出る。消したことは報告で伝える。

```structurizr
component orders.api "Components-StorefrontAPI" "Storefront API の中で、注文確定イベントの発行をどの Component が担うか。" {
    include *
    include orders.fulfillment
    autoLayout lr
}
```

`include *` で入るのは、Container 内の Component と、それらと直接つながる要素（ここでは購入者、決済代行、Event Broker、Order DB）だけである。問いの答えに Container の外の要素が要るときは、その要素を名前で `include` する。この例では、発行したイベントを誰が受け取るかまで読めるように Fulfillment Worker を足した。

## ファイルの分割

一ファイルから始める。変更箇所を追いにくくなったら、`workspace.dsl` を入口に保って `!include` で分割する（例：`model/people.dsl`、`model/platform.dsl`、`views.dsl`）。分割しても識別子とビューキーは変えない。

## コマンド

Docker が使えるなら公式イメージを使う。`workspace.dsl` のあるディレクトリをマウントする（以下は既定の `docs/c4/` の場合）。

```bash
# 構文の検証
docker run --rm -v "$PWD/docs/c4:/usr/local/structurizr" \
  structurizr/structurizr validate -workspace workspace.dsl

# ローカルプレビュー（http://localhost:8080 を開く）
docker run -it --rm -p 8080:8080 -v "$PWD/docs/c4:/usr/local/structurizr" \
  structurizr/structurizr local

# PNG への書き出し（ビューごとに画像が出る。描画の確認で自分で見る。2026.04.19 以降）
docker run --rm -v "$PWD/docs/c4:/usr/local/structurizr" \
  structurizr/structurizr export -workspace workspace.dsl -format png -output images

# Mermaid への書き出し（ビューごとに .mmd が出る）
docker run --rm -v "$PWD/docs/c4:/usr/local/structurizr" \
  structurizr/structurizr export -workspace workspace.dsl -format mermaid -output mermaid

# 静的 HTML への書き出し（常設の閲覧先が必要なとき）
docker run --rm -v "$PWD/docs/c4:/usr/local/structurizr" \
  structurizr/structurizr export -workspace workspace.dsl -format static -output site
```

Java があれば、Docker の代わりに `java -jar structurizr.war <command> ...` で同じコマンドが使える。プロジェクトが旧来の `structurizr/cli` や `structurizr/lite` を使っていれば、そちらに合わせる（`validate`、`export` の主な引数は同じ）。

用途ごとの使い分け：

| 用途 | 方法 |
|---|---|
| 執筆中の確認 | Structurizr local で対象ビューを開く |
| PR・Markdown・チャットでのレビュー | 共有が要るビューだけを Mermaid に書き出す。直すときは DSL を直して書き出し直す |
| チームの常設の閲覧先 | 静的 HTML に書き出す。DSL を変えたら書き出し直す |

## 描画の点検項目

PNG に書き出した画像、Structurizr local、または書き出した Mermaid の描画で、ビューごとに確かめる。

- **問い**：ビューの `description` の問いに、図だけで答えられる。答えに要らない要素が混ざっていない。
- **境界**：対象システムと外部システムの境界が見分けられる。L2 では Container が対象システムの枠の中にある。
- **矢印**：すべての関係に向きとラベルがある。ラベルを矢印の向きに読むと文になる。双方向の矢印や、ラベルのない線がない。
- **要素**：すべての要素に名前、種類、責務の一文がある。Container と Component には技術がある。
- **読みやすさ**：ラベルが重なっていない。一つのビューの要素がおおむね 20 を超えるなら、ビューを分けるか `include` を絞る。
- **状態**：`"Planned"` は破線、`"Retiring"` は薄く描かれている。下位の `"Planned"` の関係が上位のビューに暗黙の関係として出るとき、破線になっているかも見る（暗黙の関係にタグが引き継がれるかは確かめていない）。`-AsIs` のビューに `"Planned"` の要素も関係も出ていない。
- **上下の整合**：L1 の外部システムと利用者が L2 にも出ている。L3 の Component の外向きの関係が、L2 の Container の関係と矛盾しない。

## 手で確かめること

ツールを実行できないときは、少なくとも次を読み合わせる。

- 波かっこの対応と、`workspace`・`model`・`views` の入れ子。
- 関係とビューで参照する識別子が、すべてそれより前で定義されている（hierarchical なら `system.container` の形で）。
- ビューキーが重複していない。
- `"Planned"` の要素があるなら、`-AsIs` の現状のビューもある。
- 既存の識別子、要素名、ビューキーが変わっていない。更新時は差分で確かめる。git で追跡されていないファイルなら、編集前に写しを取っておく。

## 差分の確認を促す hook の例

差分の確認を確実に呼び込みたいプロジェクトは、Claude Code の PostToolUse hook で、アーキテクチャに関わるファイルを書き換えたときに文脈を一行注入できる。スキルは hook を設定しない。使う側のプロジェクトに、必要に応じて置く。

`.claude/hooks/c4-diff-check.sh`：

```bash
#!/usr/bin/env bash
# アーキテクチャに関わるファイルの変更を、Claude の文脈に事実として伝える。
f=$(jq -r '.tool_input.file_path // empty')
if printf '%s' "$f" | grep -Eq '(docker-compose[^/]*\.ya?ml|Dockerfile|\.tf$|/k8s/|/adr/|/decisions/)'; then
  jq -n --arg f "$f" '{hookSpecificOutput: {hookEventName: "PostToolUse",
    additionalContext: ("アーキテクチャに関わるファイル " + $f + " が変更された。このプロジェクトでは、この種の変更のあとに c4-writing スキルの差分の確認で C4 モデルとのずれを確かめる。")}}'
fi
```

`.claude/settings.json`：

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": ".claude/hooks/c4-diff-check.sh" }
        ]
      }
    ]
  }
}
```

- 標準出力をそのまま出しても Claude には届かない。`hookSpecificOutput.additionalContext` の JSON で返す。
- 文面は命令ではなく事実として書く。命令口調の注入は、プロンプトインジェクションとして扱われることがある。
- 対象のパターンは、プロジェクトの構成（IaC の置き場所、ADR のディレクトリ、依存の定義ファイルなど）に合わせて変える。
