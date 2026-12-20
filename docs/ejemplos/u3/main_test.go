package main

import (
	"bytes"
	"errors"
	"os/exec"
	"path/filepath"
	"testing"
)

func TestTerminal(t *testing.T) {
	if testing.Short() {
		t.Skip("requiere compilar y ejecutar el programa")
	}
	binario := filepath.Join(t.TempDir(), "recibo.exe")
	if mensaje, err := exec.Command("go", "build", "-o", binario, ".").CombinedOutput(); err != nil {
		t.Fatalf("compilación: %v\n%s", err, mensaje)
	}
	const uso = "Uso: recibo CENTAVOS DESCUENTO\n"
	const monto = "Los centavos deben ser un entero entre 0 y 2147483647.\n"
	const tasa = "El descuento debe ser 0 o 10.\n"
	casos := []struct {
		nombre string
		args   []string
		salida string
		aviso  string
		código int
	}{
		{"con descuento", []string{"4500", "10"}, "Total: 4050 centavos\n", "", 0},
		{"sin descuento", []string{"4500", "0"}, "Total: 4500 centavos\n", "", 0},
		{"truncamiento", []string{"19", "10"}, "Total: 18 centavos\n", "", 0},
		{"cero", []string{"0", "10"}, "Total: 0 centavos\n", "", 0},
		{"máximo", []string{"2147483647", "10"}, "Total: 1932735283 centavos\n", "", 0},
		{"sin argumentos", nil, "", uso, 2},
		{"falta descuento", []string{"4500"}, "", uso, 2},
		{"sobra argumento", []string{"4500", "10", "0"}, "", uso, 2},
		{"texto", []string{"café", "0"}, "", monto, 2},
		{"fraccionario", []string{"1.5", "10"}, "", monto, 2},
		{"negativo", []string{"-1", "10"}, "", monto, 2},
		{"sobre el máximo", []string{"2147483648", "0"}, "", monto, 2},
		{"tasa no admitida", []string{"4500", "5"}, "", tasa, 2},
		{"tasa no numérica", []string{"4500", "diez"}, "", tasa, 2},
		{"tasa negativa", []string{"4500", "-10"}, "", tasa, 2},
		{"tasa con prefijo", []string{"4500", "010"}, "", tasa, 2},
	}
	for _, caso := range casos {
		t.Run(caso.nombre, func(t *testing.T) {
			cmd := exec.Command(binario, caso.args...)
			var salida, aviso bytes.Buffer
			cmd.Stdout, cmd.Stderr = &salida, &aviso
			var fallo *exec.ExitError
			if err := cmd.Run(); err != nil && !errors.As(err, &fallo) {
				t.Fatal(err)
			}
			if código := cmd.ProcessState.ExitCode(); código != caso.código || salida.String() != caso.salida || aviso.String() != caso.aviso {
				t.Errorf("código=%d, salida=%q, error=%q; se esperaba %d, %q, %q", código, salida.String(), aviso.String(), caso.código, caso.salida, caso.aviso)
			}
		})
	}
}
