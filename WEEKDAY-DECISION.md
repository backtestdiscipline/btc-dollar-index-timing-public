# Weekday carry matches the sample count and widens the performance gap
A single pre-specified calendar change supplies 625 evaluation outcomes and 1,826 weekday returns over the complete sample, matching the paper's reported counts. DXY lacked one earlier training date and five evaluation weekdays. Only DXY prices were carried forward. The paper does not disclose how its feed or model handled these dates.

| VAR | Joint-calendar gross | Weekday gross | Weekday correct | Weekday long |
|---|---:|---:|---:|---:|
| With constant | −22.50% | −37.28% | 297/625 | 464/625 |
| Without constant | +13.17% | −46.56% | 311/625 | 334/625 |

These are gross sums of held BTC/USD log returns. The passive sum stayed +15.8362%, and the prior model controls reconciled. The five split holding intervals improved the gross sums by 4.31 and 4.68 points, respectively. Positions on the other 615 intervals contributed changes of −19.10 and −64.41 points. The calendar alters the training history as well as splitting multi-day BTC moves. No-intercept accuracy rose to 49.76% despite the loss. Neither calendar reconstruction recovered the paper's +81%. This comparison used the existing development history and supplies no new EUR account or holdout result.
