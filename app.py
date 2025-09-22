from flask import Flask, render_template, request
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit.visualization import plot_histogram, plot_bloch_multivector
from qiskit.quantum_info import Statevector
import io, base64
import matplotlib.pyplot as plt



app = Flask(__name__)

def fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")

@app.route("/", methods=["GET", "POST"])
def index():
    circuit_img = None
    hist_img = None
    bloch_img = None
    result_counts = None

    if request.method == "POST":
        qubits = int(request.form.get("qubits", 1))

        # Build a simple demo circuit
        qc = QuantumCircuit(qubits)
        qc.h(0)  # apply Hadamard on first qubit
        if qubits > 1:
            qc.cx(0, 1)  # entangle

        qc.measure_all()

        # ---- Circuit image ----
        fig1 = qc.draw(output="mpl")
        circuit_img = fig_to_base64(fig1)

        # ---- Simulation results ----
        sim = Aer.get_backend("aer_simulator")
        transpiled = transpile(qc, sim)
        qobj = assemble(transpiled)
        result = sim.run(qobj).result()
        result_counts = result.get_counts()

        fig2 = plot_histogram(result_counts)
        hist_img = fig_to_base64(fig2)

        # ---- Bloch sphere ----
        state = Statevector.from_instruction(qc.remove_final_measurements(inplace=False))
        fig3 = plot_bloch_multivector(state)
        bloch_img = fig_to_base64(fig3)

    return render_template("index.html",
                           circuit_img=circuit_img,
                           hist_img=hist_img,
                           bloch_img=bloch_img,
                           result_counts=result_counts)

if __name__ == "__main__":
    app.run(debug=True)
