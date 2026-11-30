workspace "Release Platform" "リリースの作成から公開までを担う社内基盤" {

    !identifiers hierarchical

    model {
        dev = person "開発者" "リリースを作成し、公開を承認する。"

        gh = softwareSystem "GitHub" "リポジトリとリリースを管理する外部サービス。" {
            tags "External"
        }

        rp = softwareSystem "Release Platform" "リリースの作成、検証、公開を自動化する。" {
            cp = container "Control Plane" "リリースの受付と状態管理を担う API。" "Go"
            wk = container "Release Worker" "公開ジョブを実行する。" "Go"
            q = container "Job Queue" "実行待ちのジョブを保持する。" "Redis" {
                tags "Database"
            }
            db = container "Release DB" "リリースと承認の記録を保存する。" "PostgreSQL" {
                tags "Database"
            }
        }

        dev -> rp.cp "リリースを作成し、承認する" "HTTPS/JSON"
        rp.cp -> rp.db "リリースの状態を読み書きする" "SQL"
        rp.cp -> rp.q "公開ジョブを登録する" "Redis protocol"
        rp.wk -> rp.q "公開ジョブを取り出す" "Redis protocol"
        rp.wk -> gh "リリースを公開する" "HTTPS/REST"
    }

    views {
        systemContext rp "Context" "Release Platform は誰に使われ、何とつながっているか。" {
            include *
        }

        container rp "Runtime" "Release Platform では何が動き、どう依存しているか。" {
            include *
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
        }
    }
}
