// ProOS (2307): the Supervisor's reasons in plain words; anything not listed is shown with its words spaced out.
(function () {
  var W = {
    docker: "The system's container service is not right",
    supervisor: "The system manager is not right",
    setup: "The box did not finish setting up",
    privileged: "The system is missing a permission it needs",
    untrusted: "Something unexpected is installed",
    network_interface: "The network is not set up correctly",
    content_trust: "A system download could not be checked",
    os: "The box's operating system is not the expected one",
    os_version: "The box's operating system needs updating",
    network_manager: "The network service is not running",
    connectivity_check: "The internet check is turned off",
    job_conditions: "Some system checks are turned off",
    systemd: "A system service is missing",
    systemd_journal: "The system log service is missing",
    dbus: "A system service is not running",
    lxc: "The box is running inside another system",
    apparmor: "A security service is not running",
    cgroup_version: "The system is set up the wrong way",
    restart_policy: "A system part will not restart on its own",
    software: "Unexpected software is installed",
    source_mods: "The system's own files have been changed",
    dns_server: "The name service is not set up correctly",
    docker_version: "The container service is out of date",
    docker_configuration: "The container service is set up the wrong way",
    docker_gateway_unprotected: "The box's inner network is open",
    supervisor_version: "The system manager is out of date",
    virtualization_image: "The box is running as a virtual machine image"
  };
  document.querySelectorAll("[data-reason]").forEach(function (el) {
    var r = el.getAttribute("data-reason");
    el.textContent = W[r] || r.replace(/_/g, " ").replace(/^./, function (c) { return c.toUpperCase(); });
  });
})();
