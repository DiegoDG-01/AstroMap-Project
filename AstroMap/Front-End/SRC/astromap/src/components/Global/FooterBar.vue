<script setup lang="ts">
import Logo from "@/assets/logo.png";
</script>

<template>
  <footer class="border-top border-dark text-white">
    <div class="container py-vh-4 text-secondary fw-lighter">
      <div class="row">
        <div class="col-12 col-lg-5 py-4 text-center text-lg-start">
          <a class="navbar-brand pe-md-4 fs-4 col-12 col-md-auto text-center">
            <img alt="logo" width="40" height="45" :src="Logo">
            <span class="ms-md-1 mt-1 fw-bolder me-md-5">AstroMap</span>
          </a>
        </div>
        <div class="col">
          <span class="h6">About</span>
          <ul class="nav flex-column">
            <li class="nav-item">
              <router-link to="/about" class="link-fancy link-fancy-light">About us</router-link>
            </li>
            <li class="nav-item">
              <router-link to="/contact" class="link-fancy link-fancy-light">Contact</router-link>
            </li>
          </ul>
        </div>
        <div class="col">
          <span class="h6">Social</span>
          <ul class="nav flex-column">
            <li class="nav-item">
              <a class="link-fancy link-fancy-light" href="#">Facebook</a>
            </li>
            <li class="nav-item">
              <a class="link-fancy link-fancy-light" href="#">Twitter</a>
            </li>
            <li class="nav-item">
              <a class="link-fancy link-fancy-light" href="#">Instagram</a>
            </li>
          </ul>
        </div>
        <div class="col">
          <span class="h6">Support</span>
          <ul class="nav flex-column">
            <li class="nav-item">
              <router-link to="/faq" class="link-fancy link-fancy-light">FAQ</router-link>
            </li>
            <li class="nav-item">
              <a class="link-fancy link-fancy-light" href="#">Terms</a>
            </li>
            <li class="nav-item">
              <a class="link-fancy link-fancy-light" href="#">Privacy</a>
            </li>
          </ul>
        </div>
      </div>
    </div>
    <div class="container text-center small py-vh-2 border-top border-dark text-secondary">
      AstroMap by <a href="https://diegodg.com.mx/" class="link-fancy link-fancy-light">DiegoDG</a>
      <br>
      Design influenced by <a href="https://templatedeck.com/" class="link-fancy link-fancy-light">TemplateDeck</a>
    </div>
  </footer>
</template>

<style scoped>
</style>