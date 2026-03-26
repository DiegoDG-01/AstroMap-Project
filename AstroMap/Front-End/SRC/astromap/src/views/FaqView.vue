<script setup lang="ts">
import NavBar from "@/components/Global/NavBar.vue";
import FooterBar from "@/components/Global/FooterBar.vue";

import BoxInfo from "@/components/Information/BoxInfo.vue";
</script>

<template>

  <NavBar />

  <div class="container text-white">
    <div class="row d-flex justify-content-center py-vh-5 pb-0">
      <div class="col-12 col-lg-10 col-xl-8">
        <div class="row">
          <div class="col-12">
            <h1 class="display-1 fw-bold">Preguntas Frecuentes</h1>
            <p class="lead pt-5 mt-5">
              ¡En Astromap, estamos aquí para responder todas tus preguntas! Hemos recopilado una lista de
              preguntas que seran de utilidad para entender nuestra plataforma. Nuestro objetivo es
              brindarte la información necesaria de manera clara y concisa. Así que no dudes en explorar
              nuestras FAQ.
            </p>
          </div>
        </div>
      </div>
      <div class="col-12 col-lg-10 col-xl-8 mb-5">

        <BoxInfo
            title="01. ¿Qué significa que AstroMap esté en fase beta?"
            info="AstroMap aún se encuentra en fase beta, lo que significa que estamos
              trabajando en mejoras y optimizaciones para mejorar la calidad de la aplicación. Como
              resultado, algunos errores o problemas técnicos pueden ocurrir al usar la aplicación.
              Agradecemos cualquier comentario que tengas para ayudarnos a mejorar AstroMap."
        />
        <BoxInfo
            title="02. ¿Cómo puedo ayudar a mejorar AstroMap durante su fase beta?"
            info="Si te gustaría ayudarnos a mejorar AstroMap,
              puedes informarnos de cualquier error o problema que encuentres mientras usas la aplicación
              a través de nuestras redes sociales. También puedes enviarnos tus comentarios y sugerencias de mejora
              a través de nuestro correo electrónico contacto@astromap.app
              Agradecemos cualquier ayuda que puedas brindarnos para mejorar la aplicación."
        />

        <BoxInfo
            title="03. ¿Cómo puedo estar al tanto de las actualizaciones y nuevas funcionalidades de AstroMap?"
            info="Para estar al tanto de las actualizaciones y nuevas funcionalidades de
              AstroMap, puedes seguirnos en nuestras redes sociales. También puedes visitar regularmente
              la sección de noticias y actualizaciones en nuestro sitio web para obtener información
              actualizada sobre el desarrollo de la aplicación."
        />

        <BoxInfo
            isHTML
            title="04. ¿Qué ofrece nuestra plataforma para los amantes de la
              astronomía?"
            info='Nuestra plataforma te brinda una experiencia completa para
              explorar el universo desde la comodidad de tu dispositivo. Aquí tienes algunas de nuestras
              emocionantes funcionalidades

            <h3 class="h4 mt-3 text-white">Imágenes Astronómicas del Día</h3>
            <p class="text-secondary">Descubre la belleza del cosmos con las imágenes más relevantes del día
              seleccionadas por la NASA. Cada día, te presentamos una nueva imagen fascinante que te
              transportará a lo más profundo del espacio.</p>

            <h3 class="h4 mt-3 text-white">Seguimiento de Satélites en Órbita Baja</h3>
            <p class="text-secondary">Sigue la actividad de los satelites en la órbita baja de la Tierra en tiempo
              real.</p>

            <h3 class="h4 mt-3 text-white">Generación de Mapas Estelares</h3>
            <p class="text-secondary"> Mantenemos la generación de mapas estelares. Estos mapas te permiten explorar el
              cielo nocturno y descubrir la posición de las estrellas desde tu ubicación></p>

            <p class="text-secondary mt-4">Esperen nuevas funcionalidades emocionantes que estamos
              desarrollando para enriquecer aún más su experiencia.</p>'
        />

        <BoxInfo
            title="05. ¿Puedo utilizar las imágenes generadas por AstroMap para fines comerciales?"
            info="AstroMap es una aplicación gratuita que se proporciona únicamente para
              uso personal. No se permite el uso de las imágenes generadas por AstroMap con fines
              comerciales, incluyendo la reventa o el uso en productos comerciales. Si deseas utilizar las
              imágenes generadas por AstroMap con fines comerciales, debes obtener permiso previo de los
              propietarios de la aplicación y de los derechos de autor correspondientes."
        />
      </div>
    </div>
  </div>

  <FooterBar />
</template>

<style scoped>
</style>