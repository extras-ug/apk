package com.elijah.delivery

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ShoppingCart
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val Ink = Color(0xFF101010)
private val Panel = Color(0xFF1B1B1B)
private val Gold = Color(0xFFFFA726)
private val Muted = Color(0xFFBDBDBD)


data class Product(val name: String, val description: String, val price: Int, val emoji: String)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { DeliveryApp() }
    }
}


@Composable
fun DeliveryApp() {
    val products = listOf(
        Product("Fresh groceries", "Everyday essentials", 12000, "🥬"),
        Product("Hot meal", "Freshly prepared meals", 18000, "🍲"),
        Product("Bakery box", "Bread and pastries", 9000, "🥐"),
        Product("Drinks", "Cold refreshments", 5000, "🥤"),
        Product("Shop package", "Convenient store items", 15000, "🛍️")
    )
    var cart by remember { mutableStateOf(listOf<Product>()) }
    var screen by remember { mutableStateOf("home") }
    var query by remember { mutableStateOf("") }
    var address by remember { mutableStateOf("") }
    var submitted by remember { mutableStateOf(false) }
    val filtered = products.filter { it.name.contains(query, true) || it.description.contains(query, true) }
    val total = cart.sumOf { it.price }

    MaterialTheme(colorScheme = darkColorScheme(primary = Gold, background = Ink, surface = Panel)) {
        Scaffold(containerColor = Ink, bottomBar = {
            NavigationBar(containerColor = Panel) {
                NavigationBarItem(selected = screen == "home", onClick = { screen = "home" }, icon = { Text("⌂") }, label = { Text("Home") })
                NavigationBarItem(selected = screen == "cart", onClick = { screen = "cart" }, icon = { Icon(Icons.Default.ShoppingCart, null) }, label = { Text("Cart (${cart.size})") })
                NavigationBarItem(selected = screen == "track", onClick = { screen = "track" }, icon = { Icon(Icons.Default.LocationOn, null) }, label = { Text("Track") })
            }
        }) { pad ->
            Column(Modifier.fillMaxSize().padding(pad).padding(horizontal = 18.dp)) {
                when (screen) {
                    "home" -> {
                        Spacer(Modifier.height(20.dp))
                        Text("ELIJAH DELIVERY", color = Gold, fontWeight = FontWeight.Black, letterSpacing = 2.sp)
                        Text("What can we deliver?", color = Color.White, fontSize = 27.sp, fontWeight = FontWeight.Bold)
                        Text("Order from your favorite places.", color = Muted)
                        Spacer(Modifier.height(14.dp))
                        OutlinedTextField(query, { query = it }, modifier = Modifier.fillMaxWidth(), placeholder = { Text("Search items") }, leadingIcon = { Icon(Icons.Default.Search, null) }, singleLine = true)
                        Spacer(Modifier.height(14.dp))
                        LazyColumn(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            items(filtered) { product ->
                                ProductCard(product, onAdd = { cart = cart + product })
                            }
                        }
                    }
                    "cart" -> {
                        Spacer(Modifier.height(22.dp)); Text("Your cart", color = Gold, fontSize = 26.sp, fontWeight = FontWeight.Bold)
                        if (cart.isEmpty()) Text("Your cart is empty.", color = Muted, modifier = Modifier.padding(top = 16.dp))
                        LazyColumn(Modifier.weight(1f)) { items(cart) { p -> ProductCard(p, onAdd = { cart = cart + p }, showAdd = false) } }
                        Text("Total: UGX ${total}", color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                        OutlinedTextField(address, { address = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Delivery address") }, placeholder = { Text("Enter location / landmark") })
                        Button(onClick = { submitted = cart.isNotEmpty() && address.isNotBlank() }, enabled = cart.isNotEmpty() && address.isNotBlank(), modifier = Modifier.fillMaxWidth().padding(vertical = 12.dp), colors = ButtonDefaults.buttonColors(containerColor = Gold, contentColor = Ink) ) { Text("Place demo order") }
                        if (submitted) Text("Demo order submitted! Order tracking is available in the Track tab.", color = Gold, modifier = Modifier.padding(bottom = 10.dp))
                    }
                    else -> {
                        Spacer(Modifier.height(22.dp)); Text("Order tracking", color = Gold, fontSize = 26.sp, fontWeight = FontWeight.Bold)
                        Spacer(Modifier.height(20.dp))
                        if (!submitted) Text("Place a demo order from your cart to see the order status here.", color = Muted)
                        else Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
                            listOf("Order received", "Preparing order", "Rider assigned", "On the way", "Delivered").forEachIndexed { i, status ->
                                Row(verticalAlignment = Alignment.CenterVertically) { Text(if (i == 0) "●" else "○", color = Gold, fontSize = 22.sp); Spacer(Modifier.width(12.dp)); Text(status, color = Color.White, fontSize = 18.sp) }
                            }
                            Text("Tracking is simulated in this demo.", color = Muted)
                        }
                    }
                }
            }
        }
    }
}


@Composable
fun ProductCard(product: Product, onAdd: () -> Unit, showAdd: Boolean = true) {
    Row(Modifier.fillMaxWidth().background(Panel, RoundedCornerShape(18.dp)).padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.size(64.dp).background(Color(0xFF292929), RoundedCornerShape(14.dp)), contentAlignment = Alignment.Center) { Text(product.emoji, fontSize = 32.sp) }
        Spacer(Modifier.width(12.dp))
        Column(Modifier.weight(1f)) {
            Text(product.name, color = Color.White, fontWeight = FontWeight.Bold, fontSize = 17.sp)
            Text(product.description, color = Muted, fontSize = 12.sp)
            Text("UGX ${product.price}", color = Gold, fontWeight = FontWeight.SemiBold)
        }
        if (showAdd) Button(onClick = onAdd, colors = ButtonDefaults.buttonColors(containerColor = Gold, contentColor = Ink)) { Text("Add") }
    }
}
