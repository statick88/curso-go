package main

import "fmt"

func total(subtotal int, aplicar bool) int {
	if aplicar {
		return subtotal - subtotal/10
	}
	return subtotal
}

func main() {
	fmt.Println("Total:", total(4500, true), "centavos")
}
