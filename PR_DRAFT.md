## Which lab

lab-04 (Section 1 готова, Section 2 чекає на state backend)

## What I did

**Section 1.** `lab-04/terraform/`: network, volume, `postgres:16-alpine`, два `nginx:1.27-alpine` через один ресурс з `count = 2`, і proxy, який єдиний має `ports` (`var.bind_ip`:`var.port`). Конфіг proxy рендериться `templatefile()` з `nginx.conf.tftpl`, upstream генерується циклом `%{ for }`.

- **Що створилось і в якому порядку:** volume, `random_password`, обидва образи і network не залежать одне від одного і стартують одразу. Потім `db` (чекає network, образ, volume, пароль), потім `app[0]` і `app[1]` (чекають network і образ nginx), останнім `lb`. Порядок задають посилання між ресурсами, `depends_on` я не писав. Для `lb` це `docker_container.app[*].name` в аргументах `templatefile`, тому proxy завжди після web-копій.
- **Upstream block:**
  ```
  upstream web {
      server app-web-0:80;
      server app-web-1:80;
  }
  ```
  Після `count = 3`: _TODO вставити після запуску, а не здогадку_.
- **Чому в БД немає `ports`, і вона працює:** `ports` публікує порт на хості. Контейнери на одній user-defined network бачать одне одного за ім'ям через вбудований DNS докера, тому `app-db:5432` доступний усередині network без публікації. _TODO: я не перевіряв реальне з'єднання з БД, лише що контейнер піднявся._

**Section 2.** _TODO після плагіна state: де лежить state, що було б на другому запуску, що надрукував `destroy`._

## Alternatives, and the price of what I chose

_TODO своїми словами. Реальні рішення, з яких можна вибрати:_

- Один шаблон для web-копій і proxy замість двох файлів. Відкинуто: `$hostname` має віддавати кожна копія, а proxy проксіює, тож конфіги різні.
- Імена `web-0`, `web-1` руками в шаблоні замість циклу. Дешевше, але зміна `count` потребує правки файлу.

## The measurements

Локальний запуск на моїй машині (Docker 29, Terraform 1.17.3), не в CI:

```
Apply complete! Resources: 9 added, 0 changed, 0 destroyed.
second plan: exit 0
GET /health  -> 200 "ok"
GET /whoami x20 -> 9x d9177041c683, 11x f5a0dd2ce3ad
Destroy complete! Resources: 9 destroyed.  (контейнерів, network, volume не лишилось)
```

Перші 10 запитів `/whoami` потрапили в одну копію: кожен воркер nginx веде власний лічильник round-robin.

## Sources

_TODO_

## AI tools

_TODO чесно: Claude Code, перша версія файлів, я їх переписав/виправив (приклади: `var.ame`, healthcheck)._

---

- [ ] the required sections are green
- [ ] `.env` is not committed, and has never been committed
- [ ] I can explain every line of this diff
