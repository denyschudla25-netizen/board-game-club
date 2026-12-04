workspace "BoardGameClub" "Board game booking system" {

    model {
        customer = person "Customer" "Browses board games, creates and cancels bookings."

        administrator = person "Administrator" "Confirms bookings, issues board games and completes bookings."

        boardGameClub = softwareSystem "BoardGameClub" "Manages board game bookings and notifications." {

            webApp = container "Web App" "Displays board games, available time slots and booking information." "HTML, JavaScript" "Browser"

            api = container "API" "Processes bookings, enforces business rules and sends notifications." "Python, Flask"

            database = container "Database" "Stores users, categories, board games, bookings and notifications." "SQLite" "Database"
        }

        emailService = softwareSystem "E-mail Service" "Delivers booking notifications to customers." "External"

        customer -> webApp "Browses games, creates and cancels bookings"

        administrator -> webApp "Confirms bookings, issues games and completes bookings"

        webApp -> api "Calls REST API" "JSON/HTTP"

        api -> database "Reads and writes data" "SQL"

        api -> emailService "Sends booking notifications" "HTTPS"
    }

    views {
        systemContext boardGameClub "context" {
            include *
            autolayout tb
        }

        container boardGameClub "containers" {
            include *
            autolayout tb
        }

        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }

            element "Software System" {
                background #1168bd
                color #ffffff
            }

            element "External" {
                background #8a8a8a
                color #ffffff
            }

            element "Container" {
                background #438dd5
                color #ffffff
            }

            element "Database" {
                shape Cylinder
            }

            element "Browser" {
                shape WebBrowser
            }
        }
    }
}