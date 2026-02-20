// Cart functionality

class CartManager {
    constructor() {
        this.cartItems = [];
        this.cart_items_count = 0;
        this.initializeCart();
        this.headers = {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        }
    };

    initializeCart() {
        this.loadCartFromStorage();
        this.setupEventListeners();
        // load the cart_items_count from the header cart count
        // console.log(document.querySelector('#hearder-cart-count'))
        const cart_count_el = document.querySelector('#hearder-cart-count')
        this.cart_items_count = Number(cart_count_el.dataset.cartItemsCount || 0)
    };

    loadCartFromStorage() {
        const cartData = localStorage.getItem('fastfood_cart');
        if (cartData) {
            this.cartItems = JSON.parse(cartData);
            this.updateCartDisplay();
        }
    };

    // saveCartToStorage() {
    //     localStorage.setItem('fastfood_cart', JSON.stringify(this.cartItems));
    // }

    setupEventListeners() {
        // Add to cart buttons
        document.querySelectorAll('.add-to-cart').forEach(button => {
            button.addEventListener('click', (e) => this.addToCart(e));
        });

        // Cart quantity controls
        document.querySelectorAll('.cart-quantity').forEach(input => {
            input.addEventListener('change', (e) => this.updateQuantity(e));
        });

        document.querySelectorAll('.cart-plus').forEach(button => {
            button.addEventListener('click', (e) => this.incrementQuantity(e));
        });

        document.querySelectorAll('.cart-minus').forEach(button => {
            button.addEventListener('click', (e) => this.decrementQuantity(e));
        });

        // Remove from cart buttons
        document.querySelectorAll('.cart-remove').forEach(button => {
            button.addEventListener('click', (e) => this.removeFromCart(e));
        });

        // Clear cart button
        const clearCartBtn = document.getElementById('clear-cart');
        if (clearCartBtn) {
            clearCartBtn.addEventListener('click', () => this.clearCart());
        }
    };

    addToCart(event) {
        const button = event.currentTarget;
        const buttonText = button.querySelector('.btn-text')
        const buttonSpinner = button.querySelector('.btn-spinner')

        const dataset = button.closest('.product-card').dataset
        const productId = dataset.itemId;
        const productName = dataset.productName;
        const productPrice = parseFloat(dataset.productPrice);

        const quantity = parseInt(button.dataset.quantity) || 1;

        // Show loading icon
        button.disabled = true;
        buttonText.classList.add('hidden');
        buttonSpinner.classList.remove('hidden');

        this.serverAddItem(productId, productName, quantity)
            .finally(() => {
                // make the button active, remove the spinner and show the add to cart text
                // just in case the produc is removed from cart the button must be as it was at 1st
                button.disabled = false;
                buttonText.classList.remove('hidden');
                buttonSpinner.classList.add('hidden');
            });
    };

    async serverAddItem(productId, productName, quantity = 1) {
        try {
            const response = await fetch('/add-to-cart/', {
                method: 'POST',
                headers: this.headers,
                body: JSON.stringify({
                    product_id: productId,
                    quantity: quantity
                })
            });

            if (response.ok) {
                const data = await response.json();

                if (data.success) {
                    this.showNotification(`${productName} added to cart!`, 'success');
                    this.setCartCount(data.cart_items_count)

                    console.log(productId, 'pid')
                    // on success show the quantity input group and hide the add cart
                    const cartItemEl = document.querySelector(`.product-card[data-item-id='${productId}']`)
                    const inputGroup = cartItemEl.querySelector('.input-group')
                    inputGroup.querySelector('.cart-quantity').value = quantity
                    cartItemEl.querySelector('.add-to-cart').classList.add('hidden')
                    inputGroup.style.display = 'flex'
                    if(inputGroup.classList.contains('hidden')) inputGroup.classList.remove('hidden')
                } else {
                    this.showNotification(`Failed to add item ${productName} to cart!`, 'danger');
                }
                console.log(data);
            }
        } catch (error) {
            console.error('Failed to add item to server:', error);
            this.showNotification(`Failed to add item ${productName} to cart!`, 'danger');
        }
    };

    // addItem(productId, productName, productPrice, quantity = 1) {
    //     const existingItem = this.cartItems.find(item => item.id === productId);

    //     if (existingItem) {
    //         existingItem.quantity += quantity;
    //     } else {
    //         this.cartItems.push({
    //             id: productId,
    //             name: productName,
    //             price: productPrice,
    //             quantity: quantity
    //         });
    //     }

    //     // this.saveCartToStorage();
    //     // this.updateCartDisplay();
    // }

    updateQuantity(event) {
        const input = event.target;
        const productId = input.closest('.cart-item').dataset.itemId;
        const quantity = parseInt(input.value);

        this.serverUpdateQuantity(productId, quantity)
    }

    async serverUpdateQuantity(itemId, quantity) {
        // item id is either product or cart_item id
        try {
            const response = await fetch('/update-cart-item/', {
                method: 'POST',
                headers: this.headers,
                body: JSON.stringify({
                    item_id: itemId,
                    quantity: quantity
                })
            });

            if (response.ok) {
                const data = await response.json();

                if (data.success) {
                    this.showNotification(`Updated item count!`, 'success');
                    this.setCartCount(data.cart_items_count)
                } else {
                    this.showNotification(`Failed to update item count to server`, 'danger');
                }
                console.log(data);
            }
        }
        catch {
            console.error('Failed to update item count to server:', error);
            this.showNotification(`Failed to update item count to server`, 'danger');
        }
        this.updateOrderSummary()
    }


    showSpinner(input, spinner) {
        // Show loading icon
        input.disabled = true;
        buttonText.classList.add('hidden');
        buttonSpinner.classList.remove('hidden');
    }

    hideSpinner(inputClass, spinnerClass) {

    }

    incrementQuantity(event) {
        const button = event.currentTarget;
        const input = button.closest('.input-group').querySelector('.cart-quantity');

        const itemdata = input.closest('.cart-item, .product-card').dataset
        const itemId = itemdata.productId || itemdata.itemId;

        const currentQuantity = parseInt(input.value);
        const spinner = button.parentElement.querySelector('.btn-spinner')

        if (currentQuantity < 10) {
            // Show loading icon
            input.disabled = true;
            input.classList.add('hidden');
            spinner.classList.remove('hidden');

            input.value = currentQuantity + 1;
            this.serverUpdateQuantity(itemId, currentQuantity + 1)
                .finally(() => {
                    // Hide loading icon
                    input.disabled = false;
                    input.classList.remove('hidden');
                    spinner.classList.add('hidden');
                });
        }
    }

    decrementQuantity(event) {
        const button = event.currentTarget;
        const input = button.closest('.input-group').querySelector('.cart-quantity');

        const itemdata = input.closest('.cart-item, .product-card').dataset
        const itemId = itemdata.productId || itemdata.itemId;

        const currentQuantity = parseInt(input.value);
        const spinner = button.parentElement.querySelector('.btn-spinner')

        if (currentQuantity > 1) {
            // Show loading icon
            input.disabled = true;
            input.classList.add('hidden');
            spinner.classList.remove('hidden');

            input.value = currentQuantity - 1;
            this.serverUpdateQuantity(itemId, currentQuantity - 1)
                .finally(() => {
                    // Hide loading icon
                    input.disabled = false;
                    input.classList.remove('hidden');
                    spinner.classList.add('hidden');
                });
        } else {
            this.serverRemoveItem(itemId);
        }
    }

    async removeFromCart(event) {
        const button = event.currentTarget;
        const productId = button.closest('.cart-item').dataset.itemId;
        const itemName = button.closest('.cart-item').dataset.itemName;

        if (await myConfirm(`Remove ${itemName} from cart?`)) {
            this.serverRemoveItem(productId);
            this.showNotification(`${itemName} removed from cart`, 'info');
            this.updateOrderSummary();
        }
    }

    async serverRemoveItem(itemId, productName) {
        try {
            const response = await fetch('/remove-from-cart/', {
                method: 'DELETE',
                headers: this.headers,
                body: JSON.stringify({
                    'item_id': itemId,
                })
            });


            if (response.ok) {
                const data = await response.json();

                if (data.success) {
                    // this.showNotification(`${productName} removed from cart!`, 'success');
                    this.setCartCount(data.cart_items_count)

                    // if the item is deleted on cart page, remove the item entry on the table
                    const cartItemEl = document.querySelector(`.cart-item[data-item-id='${data.item_id}']`)
                    if (cartItemEl) cartItemEl.classList.add('hidden')

                    // if the item is deleted on product page, remove the input group from the product card
                    const productItemEl = document.querySelector(`.product-card[data-item-id='${data.item_id}']`)
                    if (productItemEl) {
                        const quantity_group = productItemEl.querySelector('.input-group')
                        if (quantity_group) {
                            quantity_group.classList.add('hidden')
                            productItemEl.querySelector('.add-to-cart').classList.remove('hidden')
                        }
                    }
                    // console.log(8478468484648, 'll', productItemEl)

                    this.updateOrderSummary();
                } else {
                    this.showNotification(`Failed to remove item ${productName} from cart!`, 'danger');
                }
                console.log(data);
            }
        } catch (error) {
            console.error('Failed to remove item from server:', error);
            this.showNotification(`Failed to remove item ${productName} from cart!`, 'danger');
        }
    }

    async clearCart() {
        console.log(999)
        try {
            if (this.cart_items_count > 0 && await myConfirm('Are you sure you want to clear your cart?')) {
                const response = await fetch('/clear-cart/', {
                    method: 'DELETE',
                    headers: this.headers,
                });

                if (response.ok) {
                    const data = await response.json();

                    if (data.success) {
                        this.showNotification('Cart cleared', 'info');
                        this.setCartCount(data.cart_items_count);
                        document.querySelector('#cart-items-list').classList.add('hidden');
                        document.querySelector('.empty-cart').style.display = 'block';
                    } else {
                        this.showNotification(`Failed to clear cart: ${data.message}`, 'danger');
                    }
                    console.log(data);
                }
            }

        } catch (error) {
            this.showNotification('Failed to clear cart:', 'info');
            console.error('Failed to clear cart:', error);
        }
    }

    updateCartDisplay() {
        // Update cart items table if on cart page
        const cartTable = document.querySelector('.cart-items-table');
        if (cartTable) {
            this.renderCartTable();
        }

        // Update order summary
        this.updateOrderSummary();
    }

    renderCartTable() {
        const tbody = document.querySelector('.cart-items-table tbody');
        if (!tbody) return;

        tbody.innerHTML = '';

        this.cartItems.forEach(item => {
            const row = document.createElement('tr');
            row.className = 'cart-item';
            row.dataset.itemId = item.id;

            row.innerHTML = `
                <td>
                    <div class="d-flex align-items-center">
                        <div class="me-3">
                            <img src="/static/images/products/${item.id}.jpg" 
                                 alt="${item.name}" 
                                 class="img-thumbnail" 
                                 style="width: 80px; height: 80px; object-fit: cover;">
                        </div>
                        <div>
                            <h6 class="mb-1">${item.name}</h6>
                            <p class="text-muted small mb-0">Item ID: ${item.id}</p>
                        </div>
                    </div>
                </td>
                <td>
                    <span class="price">R${item.price.toFixed(2)}</span>
                </td>
                <td>
                    <div class="input-group" style="width: 120px;">
                        <button class="btn btn-outline-secondary btn-sm cart-minus">-</button>
                        <input type="number" class="form-control form-control-sm text-center cart-quantity" 
                               value="${item.quantity}" min="1" max="10">
                        <button class="btn btn-outline-secondary btn-sm cart-plus">+</button>
                    </div>
                </td>
                <td>
                    <span class="item-total">R${(item.price * item.quantity).toFixed(2)}</span>
                </td>
                <td>
                    <button class="btn btn-sm btn-outline-danger cart-remove">
                        <i class="fas fa-trash"></i>
                    </button>
                </td>
            `;

            tbody.appendChild(row);
        });

        // Reattach event listeners to new elements
        this.setupEventListeners();
    }

    updateOrderSummary() {
        const subtotal = this.calculateSubtotal();
        const tax = subtotal * 0.08;
        const total = subtotal + tax;

        const subtotalEl = document.getElementById('subtotal');
        const taxEl = document.getElementById('tax');
        const totalEl = document.getElementById('total');

        if (subtotalEl) subtotalEl.textContent = `R${subtotal.toFixed(2)}`;
        if (taxEl) taxEl.textContent = `R${tax.toFixed(2)}`;
        if (totalEl) totalEl.textContent = `R${total.toFixed(2)}`;
    }

    calculateSubtotal() {
        const cartItems = document.querySelectorAll('.cart-item:not(.hidden)').values()
        return cartItems.reduce((total, item) => {
            const price = item.dataset.itemPrice
            const quantity = item.querySelector('.cart-quantity').value
            return total + (price * quantity);
        }, 0);
    }


    setCartCount(cart_items_count) {
        // Update cart count badge
        this.cart_items_count = cart_items_count;
        const cartCountElements = document.querySelectorAll('.cart-count');
        cartCountElements.forEach(element => {
            element.textContent = cart_items_count;
        });
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} alert-dismissible fade show notification`;
        notification.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        notification.style.position = 'fixed';
        notification.style.top = '20px';
        notification.style.right = '20px';
        notification.style.zIndex = '9999';
        notification.style.minWidth = '300px';

        document.body.appendChild(notification);

        // Auto remove after 3 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 3000);
    }

    // // Sync cart with server
    // async syncWithServer() {
    //     if (!this.cartItems.length) return;

    //     try {
    //         const response = await fetch('/api/cart/sync/', {
    //             method: 'POST',
    //             headers: {
    //                 'Content-Type': 'application/json',
    //                 'X-CSRFToken': getCookie('csrftoken')
    //             },
    //             body: JSON.stringify({
    //                 items: this.cartItems
    //             })
    //         });

    //         if (response.ok) {
    //             const data = await response.json();
    //             console.log('Cart synced with server:', data);
    //         }
    //     } catch (error) {
    //         console.error('Failed to sync cart:', error);
    //     }
    // }

    // Export cart data
    exportCartData() {
        return {
            items: this.cartItems,
            subtotal: this.calculateSubtotal(),
            tax: this.calculateSubtotal() * 0.08,
            total: this.calculateSubtotal() * 1.08,
            itemCount: this.cartItems.reduce((total, item) => total + item.quantity, 0)
        };
    }

    // Import cart data
    importCartData(cartData) {
        this.cartItems = cartData.items || [];
        // this.saveCartToStorage();
        this.updateCartDisplay();
    }
}

// Initialize cart manager when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.cartManager = new CartManager();

    // Sync cart with server periodically
    // setInterval(() => {
    //     if (window.cartManager) {
    //         window.cartManager.syncWithServer();
    //     }
    // }, 30000); // Every 30 seconds
});

// Helper function to get CSRF token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}