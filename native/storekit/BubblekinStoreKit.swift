import Foundation
import StoreKit
import UIKit

@MainActor
@objc(BubblekinStoreKitService)
public final class BubblekinStoreKitService: NSObject {
    private let productIDs: Set<String>
    private let productsLoaded: ([String: String]?) -> Void
    private let purchaseState: (String, String) -> Void
    private let transactionReady: (String, String, Int) -> Void

    private var products: [String: Product] = [:]
    private var awaitingDelivery: [UInt64: Transaction] = [:]
    private var finished: Set<UInt64> = []
    private var updatesTask: Task<Void, Never>?
    private var recoveryTask: Task<Void, Never>?
    private var productsTask: Task<Void, Never>?
    private var purchaseTask: Task<Void, Never>?

    @objc(initWithProductIDs:productsLoaded:purchaseState:transactionReady:)
    public init(
        productIDs: [String],
        productsLoaded: @escaping ([String: String]?) -> Void,
        purchaseState: @escaping (String, String) -> Void,
        transactionReady: @escaping (String, String, Int) -> Void
    ) {
        self.productIDs = Set(productIDs)
        self.productsLoaded = productsLoaded
        self.purchaseState = purchaseState
        self.transactionReady = transactionReady
    }

    @objc public func start() {
        guard updatesTask == nil else { return }

        updatesTask = Task { [weak self] in
            for await result in Transaction.updates {
                guard let self, !Task.isCancelled else { return }
                receive(result)
            }
        }
        recoverUnfinishedTransactions()
    }

    @objc public func stop() {
        updatesTask?.cancel()
        recoveryTask?.cancel()
        productsTask?.cancel()
        purchaseTask?.cancel()
    }

    @objc public func requestProducts() {
        guard productsTask == nil else { return }

        recoverUnfinishedTransactions()
        productsTask = Task { [weak self] in
            guard let self else { return }
            defer { productsTask = nil }

            do {
                let catalog = try await Product.products(for: productIDs)
                guard !Task.isCancelled else { return }
                products.removeAll()
                for product in catalog where product.type == .consumable && productIDs.contains(product.id) {
                    products[product.id] = product
                }
                productsLoaded(products.mapValues(\.displayPrice))
            } catch {
                guard !Task.isCancelled else { return }
                products.removeAll()
                productsLoaded(nil)
            }
        }
    }

    @objc(purchaseProduct:)
    public func purchase(productID: String) {
        guard purchaseTask == nil else { return }
        guard let product = products[productID] else {
            purchaseState(productID, "failed")
            return
        }

        purchaseTask = Task { [weak self] in
            guard let self else { return }
            defer { purchaseTask = nil }

            do {
                let result = try await presentPurchase(for: product)
                guard !Task.isCancelled else { return }

                switch result {
                case .success(.verified(let transaction)):
                    guard transaction.productID == productID, deliversCoins(transaction) else {
                        purchaseState(productID, "failed")
                        return
                    }
                    purchaseState(productID, "completed")
                    offerForDelivery(transaction, retry: true)
                case .success(.unverified):
                    purchaseState(productID, "unverified")
                case .pending:
                    purchaseState(productID, "pending")
                case .userCancelled:
                    purchaseState(productID, "cancelled")
                @unknown default:
                    purchaseState(productID, "failed")
                }
            } catch {
                guard !Task.isCancelled else { return }
                purchaseState(productID, "failed")
            }
        }
    }

    @objc(finishTransaction:)
    public func finish(transactionID: String) {
        guard let id = UInt64(transactionID),
              let transaction = awaitingDelivery.removeValue(forKey: id) else { return }

        // Godot asks us to finish only after the wallet and transaction ID are saved together.
        finished.insert(id)
        Task { await transaction.finish() }
    }

    private func presentPurchase(for product: Product) async throws -> Product.PurchaseResult {
        if #available(iOS 17.0, *), let scene = UIApplication.shared.connectedScenes.first(where: {
            $0 is UIWindowScene && $0.activationState == .foregroundActive
        }) {
            return try await product.purchase(confirmIn: scene)
        }
        return try await product.purchase()
    }

    private func recoverUnfinishedTransactions() {
        guard recoveryTask == nil else { return }

        recoveryTask = Task { [weak self] in
            for await result in Transaction.unfinished {
                guard let self, !Task.isCancelled else { return }
                receive(result, retry: true)
            }
            self?.recoveryTask = nil
        }
    }

    private func receive(_ result: VerificationResult<Transaction>, retry: Bool = false) {
        guard case .verified(let transaction) = result else { return }
        if transaction.revocationDate != nil {
            awaitingDelivery.removeValue(forKey: transaction.id)
        } else if deliversCoins(transaction) {
            offerForDelivery(transaction, retry: retry)
        }
    }

    private func deliversCoins(_ transaction: Transaction) -> Bool {
        productIDs.contains(transaction.productID) && transaction.productType == .consumable
            && transaction.revocationDate == nil && transaction.purchasedQuantity > 0
    }

    private func offerForDelivery(_ transaction: Transaction, retry: Bool) {
        guard !finished.contains(transaction.id) else { return }
        let delivery = awaitingDelivery.updateValue(transaction, forKey: transaction.id)
        guard retry || delivery == nil else { return }

        transactionReady(String(transaction.id), transaction.productID, transaction.purchasedQuantity)
    }
}
