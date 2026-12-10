from io import BytesIO
from pathlib import Path
from time import sleep
import unittest
from unittest.mock import patch

from PIL import Image
from streamlit.testing.v1 import AppTest

from sorteador_utils import ler_participantes, logo_html


APP = Path(__file__).resolve().parents[1] / "sorteador.py"


def imagem_teste():
    arquivo = BytesIO()
    Image.new("RGB", (2, 2), "white").save(arquivo, format="PNG")
    arquivo.name = "Empresa_Teste.png"
    return arquivo


class LeituraTest(unittest.TestCase):
    def test_remove_cabecalho_vazios_e_duplicados(self):
        nomes, repetidos = ler_participantes("\ufeffNome\n Ana  Silva \n\nana silva\nJoão\n".encode())
        self.assertEqual(nomes, ["Ana Silva", "João"])
        self.assertEqual(repetidos, 1)

    def test_csv_excel_e_multiplas_colunas(self):
        nomes, _ = ler_participantes("Nome;Setor\r\nJoão;TI\r\nAndré;RH".encode("cp1252"))
        self.assertEqual(nomes, ["João", "André"])

    def test_csv_virgula_tab_e_nome_entre_aspas(self):
        for conteudo in ['Nome,Setor\n"Silva, Ana",TI\nJoão,RH', 'Nome\tSetor\nSilva, Ana\tTI\nJoão\tRH']:
            with self.subTest(conteudo=conteudo):
                self.assertEqual(ler_participantes(conteudo.encode())[0], ["Silva, Ana", "João"])

    def test_lista_sem_cabecalho(self):
        self.assertEqual(ler_participantes(b"Ana\nBruno\n")[0], ["Ana", "Bruno"])

    def test_rejeita_lista_vazia_binaria_e_csv_invalido(self):
        for conteudo in [b"", b"Nome\n \n", b"\x00Ana", b'"Ana']:
            with self.subTest(conteudo=conteudo), self.assertRaises(ValueError):
                ler_participantes(conteudo)

    def test_logo_valida_e_texto_alternativo_escapado(self):
        html = logo_html('Empresa_"<Teste>.png', imagem_teste().getvalue())
        self.assertIn("data:image/png;base64,", html)
        self.assertIn("&lt;Teste&gt;", html)
        self.assertNotIn("<Teste>", html)

    def test_logo_invalida_ou_grande(self):
        for conteudo in [b"nao e uma imagem", b"x" * (5 * 1024 * 1024 + 1)]:
            with self.subTest(tamanho=len(conteudo)), self.assertRaises(ValueError):
                logo_html("Empresa.png", conteudo)


class FluxoTest(unittest.TestCase):
    def setUp(self):
        self.csv = None
        self.logos = []

        def upload(label, **kwargs):
            return self.logos if label == "Adicionar logos" else self.csv

        self.upload_patch = patch("streamlit.file_uploader", side_effect=upload)
        self.upload_patch.start()
        self.addCleanup(self.upload_patch.stop)
        self.sleep_patch = patch("time.sleep", side_effect=lambda segundos: sleep(min(segundos, 0.001)))
        self.sleep_patch.start()
        self.addCleanup(self.sleep_patch.stop)
        self.app = AppTest.from_file(str(APP), default_timeout=10)

    def verificar_sem_erros(self):
        self.assertEqual(len(self.app.exception), 0, str(self.app.exception))

    def test_importar_sortear_esgotar_resetar_e_importar_novamente(self):
        self.csv = BytesIO("Nome\nAna\nJoão\n".encode())
        self.app.run()
        self.verificar_sem_erros()
        self.assertEqual(self.app.session_state.nomes_restantes, ["Ana", "João"])
        ganhadores = []
        for _ in range(2):
            self.app.button(key="sortear").click().run()
            self.verificar_sem_erros()
            ganhadores.append(self.app.session_state.ultimo_sorteado)
        self.assertEqual(set(ganhadores), {"Ana", "João"})
        self.assertTrue(self.app.button(key="sortear").disabled)
        self.assertEqual(len(self.app.get("download_button")), 0)

        self.csv = None
        self.app.button(key="reiniciar").click().run()
        self.verificar_sem_erros()
        self.assertEqual(self.app.session_state.participantes, [])
        self.assertIsNone(self.app.session_state.ultimo_sorteado)
        self.assertEqual(self.app.session_state.versao_lista, 1)

        # Uma nova rodada aceita inclusive o mesmo conteúdo de antes.
        self.csv = BytesIO("Nome\nAna\nJoão\n".encode())
        self.app.run()
        self.assertEqual(self.app.session_state.nomes_restantes, ["Ana", "João"])
        self.assertFalse(self.app.button(key="sortear").disabled)
        self.csv = None
        self.app.button(key="reiniciar").click().run()
        self.csv = BytesIO(b"Carla\nDiego")
        self.app.run()
        self.assertEqual(self.app.session_state.nomes_restantes, ["Carla", "Diego"])
        self.verificar_sem_erros()

    def test_logos_permanecem_apos_sorteio_e_reset(self):
        self.logos = [imagem_teste()]
        self.csv = BytesIO(b"Ana")
        self.app.run()
        for acao in [None, "sortear", "reiniciar"]:
            if acao:
                if acao == "reiniciar":
                    self.csv = None
                self.app.button(key=acao).click().run()
            self.verificar_sem_erros()
            self.assertTrue(any("Empresa Teste" in item.value for item in self.app.markdown))

    def test_csv_invalido_nao_habilita_sorteio(self):
        self.csv = BytesIO(b"Nome\n")
        self.app.run()
        self.verificar_sem_erros()
        self.assertEqual(len(self.app.error), 1)
        self.assertEqual(self.app.session_state.participantes, [])
        self.assertEqual(len(self.app.button), 0)

    def test_nome_escapado_e_rerun_nao_sorteia_novamente(self):
        self.csv = BytesIO(b"<b>Ana</b>")
        self.app.run()
        self.app.button(key="sortear").click().run()
        self.app.run()
        self.verificar_sem_erros()
        resultado = next(item.value for item in self.app.markdown if 'role="status"' in item.value)
        self.assertIn("&lt;b&gt;Ana&lt;/b&gt;", resultado)
        self.assertEqual(self.app.session_state.nomes_restantes, [])


if __name__ == "__main__":
    unittest.main()
