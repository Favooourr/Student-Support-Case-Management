
# System Architecture

```mermaid
flowchart TD
    S[Student]
    T[Support Staff]
    A[Administrator]

    subgraph TB1["TB-01: Client and application boundary"]
        B[Web Browser]
        W[Flask Application]
    end

    subgraph TB2["TB-02: Application logic"]
        AU[Authentication]
        RB[Authorisation]
        BL[Business Services]
        VA[Input Validation]
        EN[Encryption Service]
    end

    subgraph TB3["TB-03: Data storage"]
        ID[(Identity Database)]
        CD[(Case Database)]
    end

    subgraph TB4["TB-04: Audit boundary"]
        AD[(Audit Database)]
    end

    subgraph TB5["TB-05: Secret configuration"]
        K[External Secrets]
    end

    S --> B
    T --> B
    A --> B
    B -->|HTTPS in deployment| W
    W --> AU
    AU --> RB
    RB --> VA
    VA --> BL
    AU --> ID
    BL --> EN
    EN --> CD
    BL --> ID
    AU --> AD
    BL --> AD
    K --> EN
    K --> AU
```

The diagram represents the proposed logical architecture.
Internal boundaries do not constitute independent process
or network isolation.
