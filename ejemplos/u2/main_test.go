package main

import "testing"

func TestTotal(t *testing.T) {
	casos := []struct {
		nombre   string
		subtotal int
		aplicar  bool
		esperado int
	}{
		{"compra con descuento", 4500, true, 4050},
		{"sin descuento", 4500, false, 4500},
		{"fracción de centavo", 19, true, 18},
		{"primer centavo de rebaja", 10, true, 9},
		{"debajo del primer centavo", 9, true, 9},
		{"compra vacía", 0, true, 0},
	}
	for _, caso := range casos {
		t.Run(caso.nombre, func(t *testing.T) {
			if obtenido := total(caso.subtotal, caso.aplicar); obtenido != caso.esperado {
				t.Errorf("total(%d, %t) = %d; se esperaba %d", caso.subtotal, caso.aplicar, obtenido, caso.esperado)
			}
		})
	}
}
