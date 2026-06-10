const output = document.querySelector("#output");
const statusLabel = document.querySelector("#status");
const forms = document.querySelectorAll("form[data-query]");
const loadSamples = document.querySelector("#loadSamples");

async function requestJson(path) {
  statusLabel.textContent = "Consultando...";
  output.textContent = "";

  try {
    const response = await fetch(path);
    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload.detail || `Erro HTTP ${response.status}`);
    }

    statusLabel.textContent = "Consulta concluida";
    output.textContent = JSON.stringify(payload, null, 2);
  } catch (error) {
    statusLabel.textContent = "Falha na consulta";
    output.textContent = error.message;
  }
}

forms.forEach((form) => {
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const formData = new FormData(form);
    const query = form.dataset.query;

    if (query === "id") {
      requestJson(`/clientes/${encodeURIComponent(formData.get("idCliente"))}`);
      return;
    }

    if (query === "segmento") {
      requestJson(`/clientes/segmento/${encodeURIComponent(formData.get("segmento"))}`);
      return;
    }

    requestJson(`/clientes/data-atualizacao/${encodeURIComponent(formData.get("dataAtualizacao"))}`);
  });
});

loadSamples.addEventListener("click", () => {
  requestJson("/clientes?limit=10");
});
