package main

import (
	"errors"
	"fmt"
	"os"
	"strconv"
)

func total(subtotal int64, aplicar bool) int64 {
	if aplicar {
		return subtotal - subtotal/10
	}
	return subtotal
}

func compra(args []string) (int64, error) {
	if len(args) != 2 {
		return 0, errors.New("Uso: recibo CENTAVOS DESCUENTO")
	}
	subtotal, err := strconv.ParseInt(args[0], 10, 32)
	if err != nil || subtotal < 0 {
		return 0, errors.New("Los centavos deben ser un entero entre 0 y 2147483647.")
	}
	if args[1] != "0" && args[1] != "10" {
		return 0, errors.New("El descuento debe ser 0 o 10.")
	}
	return total(subtotal, args[1] == "10"), nil
}

func main() {
	importe, err := compra(os.Args[1:])
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
	fmt.Println("Total:", importe, "centavos")
}
