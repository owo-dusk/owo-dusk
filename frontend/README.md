# OwO-Dusk Site

Dashboard for [OwO-Dusk](https://github.com/owo-dusk) Project.

Tools used for components:
https://shadcn-svelte.com/


### Building yourself

By default, GitHub actions automatically builds and commits the website dashboard to `owo-dusk/website/dist` folder whenever any change is made to `development` branch of [OwO-Dusk](https://github.com/owo-dusk/owo-dusk) repository.

You may also build frontend by yourself, follow the following steps:

1) Open Terminal/Command prompt inside `owo-dusk/frontend` folder
2) Run ```bun install``` to Install required dependencies
3) Run ```bun run build``` to build the project

The content inside `owo-dusk/website/dist` should be updated with updated files once done

### Developing the site

You don't have to build every time you add new features. You can run website dashboard in development environment to make quick changes.

1) Follow till step 2 of *Building yourself* to install required dependencies
2) Simply run ```bun run dev```

A localhost port would be opened, visit it from the url in terminal, and any changes you make to `owo-dusk/frontend` should be automatically applied in the site.

If you want to test on another device on the same network, you may host the webpage in your local network (helpful for testing on mobile) by running ```bun run dev -- --host```